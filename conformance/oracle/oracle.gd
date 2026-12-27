extends SceneTree

const RANDOM_SEED := 12345
const UNARY := {"unary-": "-", "unary+": "+", "not": "not ", "~": "~"}


class ErrorLog extends Logger:
	var messages: PackedStringArray = []

	func _log_error(_function: String, _file: String, _line: int, code: String, rationale: String, _editor: bool, type: int, _traces: Array[ScriptBacktrace]) -> void:
		if type != ERROR_TYPE_WARNING:
			messages.append(rationale if rationale else code)


var log := ErrorLog.new()
var scripts := {}
var kept: Array = []


func _initialize() -> void:
	OS.add_logger(log)
	quit(run(OS.get_cmdline_user_args()))


func run(paths: PackedStringArray) -> int:
	if paths.size() != 2:
		printerr("usage: oracle.gd -- <cases.tsv> <expected.tsv>")
		return 2
	var source := FileAccess.get_file_as_string(paths[0])
	var output := FileAccess.open(paths[1], FileAccess.WRITE)
	if source.is_empty() or output == null:
		printerr("cannot open %s or %s" % [paths[0], paths[1]])
		return 2
	var lines := source.trim_suffix("\n").split("\n").slice(1)
	var totals := {"ok": 0, "ran": 0, "error": 0}
	var noisy: PackedStringArray = []
	output.store_line("id\tstatus\tresult")
	for line in lines:
		var row := line.split("\t")
		for i in row.size():
			row[i] = unescape(row[i])
		log.messages.clear()
		kept.clear()
		var outcome := run_case(row)
		totals[outcome[0]] += 1
		output.store_line("\t".join([row[0], outcome[0], escape(outcome[1])]))
		if outcome[0] == "error":
			noisy.append("%s: error: %s" % [row[0], outcome[1]])
		elif outcome[0] == "ok" and log.messages:
			noisy.append("%s: engine message: %s" % [row[0], "; ".join(log.messages)])
	output.close()
	print("\noracle report")
	for line in noisy:
		print(line)
	print("oracle: %d cases, %d ok, %d ran only, %d errors" % [lines.size(), totals.ok, totals.ran, totals.error])
	return 0 if totals.error == 0 else 1


func run_case(row: PackedStringArray) -> Array:
	var kind := row[1]
	var types := row[7].split(",", false)
	var observe := row[8]
	var target: Variant = null
	if row[9]:
		target = parse(row[9], null)
		if not matches(target, row[2]):
			return ["error", "target is not a %s: %s" % [row[2], row[9]]]
	var arguments := []
	for i in range(10, row.size()):
		var value: Variant = parse(row[i], target)
		if not matches(value, types[i - 10]):
			return ["error", "argument %d is not a %s: %s" % [i - 10, types[i - 10], row[i]]]
		arguments.append(value)
	var script := compile(expression(kind, row[2], row[3], arguments.size()), row[6] == "void")
	if script == null:
		return ["error", "does not compile: " + "; ".join(log.messages)]
	log.messages.clear()
	seed(RANDOM_SEED)
	var out := []
	script.call("run", target, arguments, out)
	if out.is_empty():
		return ["error", "; ".join(log.messages)]
	if observe == "none":
		return ["ran", ""]
	return ["ok", var_to_str(observed(observe, out[0], out[1]))]


func expression(kind: String, type: String, method: String, count: int) -> String:
	var names: PackedStringArray = []
	for i in count:
		names.append("a[%d]" % i)
	var list := "(" + ", ".join(names) + ")"
	match kind:
		"utility", "constructor":
			return method + list
		"static":
			return type + "." + method + list
		"method":
			return "t." + method + list
		"operator":
			return UNARY[method] + "t" if method in UNARY else "t %s a[0]" % method
		"member":
			return "t." + method
		"constant", "enum":
			return type + "." + method
		"index", "key":
			return "t[a[0]]"
	return ""


func compile(code: String, is_void: bool) -> GDScript:
	var key := code + (" void" if is_void else "")
	if key in scripts:
		return scripts[key]
	var script := GDScript.new()
	var body := "\t%s\n\tvar r = null\n" if is_void else "\tvar r = %s\n"
	script.source_code = "extends RefCounted\n\nstatic func run(t, a, out):\n" + body % code + "\tout.append(r)\n\tout.append(t)\n"
	if script.reload() != OK:
		return null
	scripts[key] = script
	return script


func observed(observe: String, result: Variant, target: Variant) -> Variant:
	match observe:
		"target":
			return describe(target)
		"both":
			return [describe(result), describe(target)]
		"reference":
			return result.get_ref()
		"random":
			return randi()
		"object":
			return target.get_object()
		"read_only":
			return target.is_read_only()
		"keys":
			return target.keys()
	return describe(result)


func describe(value: Variant) -> Variant:
	if value is Callable:
		return [value.is_null(), value.is_valid(), value.get_method(), value.get_argument_count(), value.get_bound_arguments(), value.get_unbound_arguments_count()]
	if value is Signal:
		return [value.is_null(), value.get_name(), not value.is_null() and value.has_connections()]
	return value


func matches(value: Variant, type: String) -> bool:
	return type == "Variant" or type_string(typeof(value)) == type


func parse(text: String, target: Variant) -> Variant:
	if not text.begins_with("@"):
		return str_to_var(text)
	var space := text.find(" ")
	var fixture := text.substr(1, space - 1)
	var rest := text.substr(space + 1)
	if fixture == "id":
		return base(rest).get_instance_id()
	if fixture == "own":
		return Callable(target.get_object(), rest)
	space = rest.find(" ")
	var member := rest.left(space)
	rest = rest.substr(space + 1)
	if fixture == "callable":
		return Callable.create(base(rest), member)
	if fixture == "bound":
		return Callable.create(base(rest), member).bind(3).unbind(1)
	if fixture == "signal":
		return Signal(base(rest), member)
	space = rest.find(" ")
	var object: Object = base(rest.substr(space + 1))
	object.connect(member, Callable(object, rest.left(space)))
	return Signal(object, member)


func base(text: String) -> Variant:
	var value: Variant = Engine.get_singleton(text.substr(1)) if text.begins_with("@") else str_to_var(text)
	kept.append(value)
	return value


func escape(text: String) -> String:
	return text.replace("\\", "\\\\").replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")


func unescape(text: String) -> String:
	return text.replace("\\\\", "\u0001").replace("\\n", "\n").replace("\\r", "\r").replace("\\t", "\t").replace("\u0001", "\\")
