extends "res://fixtures.gd"

const FRAME_EVERY := 1000

var restore := Callable()


func _initialize() -> void:
	OS.add_logger(log)
	var arguments := OS.get_cmdline_user_args()
	if arguments.size() != 3:
		printerr("usage: class_oracle.gd -- <cases.tsv> <expected.tsv> <seconds to wait>")
		quit(2)
		return
	if float(arguments[2]) > 0:
		await create_timer(float(arguments[2])).timeout
	await process_frame
	quit(await run(arguments.slice(0, 2)))


func run(paths: PackedStringArray) -> int:
	var source := FileAccess.get_file_as_string(paths[0])
	var output := FileAccess.open(paths[1], FileAccess.WRITE)
	if source.is_empty() or output == null:
		printerr("cannot open %s or %s" % [paths[0], paths[1]])
		return 2
	var count := 0
	for line in source.trim_suffix("\n").split("\n").slice(1):
		var row := line.split("\t")
		for i in row.size():
			row[i] = unescape(row[i])
		log.messages.clear()
		var outcome := run_case(row)
		if outcome[0] != "error":
			log.messages.clear()
		release()
		if outcome[0] != "error" and log.messages:
			outcome = ["error", "errors when freed: " + "; ".join(log.messages)]
		output.store_line("\t".join([row[0], outcome[0], escape(outcome[1])]))
		output.flush()
		count += 1
		if count % FRAME_EVERY == 0:
			await process_frame
	output.close()
	await process_frame
	await process_frame
	return 0


func run_case(row: PackedStringArray) -> Array:
	seed(RANDOM_SEED)
	var target := create_target(row[9])
	if row[9] and target == null or log.messages:
		return ["error", "cannot be created: " + "; ".join(log.messages)]
	var arguments := []
	for i in range(10, row.size()):
		arguments.append(argument(row[i], target))
	if log.messages:
		return ["error", "bad arguments: " + "; ".join(log.messages)]
	var reads: Array = Array(row[8].split(";")).filter(func(read: String) -> bool: return read not in ["result", "none"])
	remember(row, target, arguments, reads)
	log.messages.clear()
	seed(RANDOM_SEED)
	var out := call_case(row, target, arguments, reads)
	keep_result(target, row[3], out[0] if out else null)
	if out.is_empty() or log.messages:
		return ["error", "errors when called: " + "; ".join(log.messages)]
	if row[8] == "none":
		return ["ran", ""]
	var seen := out.slice(0 if row[8].begins_with("result") else 1).map(describe)
	return ["ok", var_to_str(seen[0] if seen.size() == 1 else seen)]


func call_case(row: PackedStringArray, target: Object, arguments: Array, reads: Array) -> Array:
	var is_static := row[1] == "static_method"
	var out := []
	if not run_line(row[2], expression("static" if is_static else "method", row[2], row[3], arguments.size()), row[6] == "void", target, arguments, out):
		return []
	flush(target)
	for read: String in reads:
		var cells := read.split(" ")
		var given := Array(cells.slice(1)).map(func(cell: String) -> String: return cell.substr(1) if cell.begins_with("=") else "a[%s]" % cell)
		if not run_line(cells[0].get_slice(".", 0), "t.%s(%s)" % [cells[0].get_slice(".", 1), ", ".join(given)], false, target, arguments, out):
			return []
	return out


func run_line(type: String, code: String, is_void: bool, target: Object, arguments: Array, out: Array) -> bool:
	var key := "%s %s" % [type, code]
	if key not in scripts:
		var script := GDScript.new()
		var body := "\t%s\n\tout.append(null)\n" if is_void else "\tvar r = %s\n\tout.append(r)\n"
		script.source_code = "extends RefCounted\n\nstatic func run(%s, a, out):\n" % ("t: " + type if code.begins_with("t.") else "t") + body % code
		if script.reload() != OK:
			return false
		scripts[key] = script
	var count := out.size()
	scripts[key].call("run", target, arguments, out)
	return out.size() > count


func flush(target: Object) -> void:
	if target is NavigationServer2D or target is NavigationServer3D:
		var map: RID = target.map_create()
		target.map_force_update(map)
		target.free_rid(map)


func read_value(target: Object, read: String, arguments: Array) -> Variant:
	var cells := read.split(" ")
	return target.callv(cells[0].get_slice(".", 1), given_values(cells, arguments))


func given_values(cells: PackedStringArray, arguments: Array) -> Array:
	return Array(cells.slice(1)).map(func(cell: String) -> Variant: return str_to_var(cell.substr(1)) if cell.begins_with("=") else arguments[int(cell)])


func remember(row: PackedStringArray, target: Object, arguments: Array, reads: Array) -> void:
	if not row[9].begins_with("@") or not row[3].contains("set_") or rids or arguments.is_empty() or reads.is_empty():
		return
	var old: Variant = read_value(target, reads[0], arguments)
	if not log.messages:
		restore = target.callv.bind(row[3], arguments.slice(0, -1) + [old])


func keep_result(target: Object, method: String, result: Variant) -> void:
	if method == "free_rid":
		rids.clear()
	if result is RID and method.contains("create"):
		rids.append([target, result, method])
	elif result is Node and result not in made:
		strays.append(result)


func undo() -> void:
	if restore.is_valid():
		restore.call()
	restore = Callable()


func release() -> void:
	undo()
	super()


func describe(value: Variant) -> Variant:
	match typeof(value):
		TYPE_OBJECT:
			return value.get_class() if is_instance_valid(value) else null
		TYPE_RID:
			return value.is_valid()
		TYPE_ARRAY:
			return value.map(describe) if holds_handle(value) else value
		TYPE_DICTIONARY:
			if not holds_handle(value):
				return value
			var out := {}
			for key: Variant in value:
				out[describe(key)] = describe(value[key])
			return out
	return super(value)


func holds_handle(value: Variant) -> bool:
	match typeof(value):
		TYPE_OBJECT, TYPE_RID, TYPE_CALLABLE, TYPE_SIGNAL:
			return true
		TYPE_ARRAY:
			return value.any(holds_handle)
		TYPE_DICTIONARY:
			return value.keys().any(holds_handle) or value.values().any(holds_handle)
	return false
