extends "res://oracle.gd"

const USAGE: PackedStringArray = [
	"4.0 4.0 5.656854152679443",
	"2.5 3 2 3",
	"cave.tscn",
	"a1true2.5res://levels/cave.tscn(4.0, 4.0)<null>hij",
	"true false",
	"ff0000ff",
	"0 3   a b 2",
]
var refused := {
	"o.int.divide.int": [1, 0, 0],
	"o.int.module.int": [1, 0, 0],
	"o.Vector2i.divide.int": [Vector2i(1, 2), 0, Vector2i()],
	"o.Vector2i.divide.Vector2i": [Vector2i(1, 2), Vector2i(1, 0), Vector2i()],
	"o.Vector3i.module.int": [Vector3i(1, 2, 3), 0, Vector3i()],
	"o.Vector4i.module.Vector4i": [Vector4i(1, 2, 3, 4), Vector4i(), Vector4i()],
	"o.String.in.Object": ["name", 0, false],
	"i.Vector2": [Vector2(1, 2), 9, 0.0],
	"i.Array": [[1], -9, null],
	"i.PackedInt32Array.set": [PackedInt32Array([1]), 9, 3],
}

var runner := BloodRunner.new()


func run(paths: PackedStringArray) -> int:
	var functions := {}
	for name in FileAccess.get_file_as_string("res://case_functions.tsv").trim_suffix("\n").split("\n"):
		functions[name] = functions.size()
	var failed := 0
	var writes := FileAccess.get_file_as_string("res://writes.tsv").trim_suffix("\n").split("\n")
	for line in writes:
		var row := line.split("\t")
		for i in row.size():
			row[i] = unescape(row[i])
		var expected: Variant = parse(row[2], null)
		var arguments := []
		for i in range(3, row.size()):
			arguments.append(parse(row[i], null))
		var given := [parse(row[2], null)] + arguments
		log.messages.clear()
		var out := []
		compile(row[1], true).call("run", expected, arguments, out)
		runner.call_case(functions[row[0]], given)
		if out.is_empty() or log.messages or not equal(given[0], out[1]):
			failed += 1
			print("%s: %s with %s: expected %s, got %s, %s" % [row[0], row[2], arguments, out, given[0], "; ".join(log.messages)])
	var constants := 0
	var orders := 0
	for line in FileAccess.get_file_as_string(paths[0]).split("\n"):
		var row := line.split("\t")
		if row.size() < 4:
			continue
		if row[1] == "operator" and row[2] == "StringName" and row[7] == "StringName" and row[3] in ["<", "<=", ">", ">="]:
			orders += 1
			var names := [parse(unescape(row[9]), null), parse(unescape(row[10]), null)]
			var order := []
			compile("t %s a[0]" % row[3], false).call("run", names[0], [names[1]], order)
			if runner.call_case(functions[row[0].left(row[0].rfind("."))], names) != order[0]:
				failed += 1
				print("%s: GDScript in this process says %s" % [row[0], order[0]])
			continue
		if row[1] != "constant":
			continue
		constants += 1
		var out := []
		compile(row[2] + "." + row[3], false).call("run", null, [], out)
		var actual: Variant = runner.call_case(functions["k.%s.%s" % [row[2], row[3]]], [null])
		if not equal(actual, out[0]):
			failed += 1
			print("%s: expected exactly %s, got %s" % [row[0], out[0], actual])
	for name in refused:
		var given: Array = refused[name].duplicate()
		var wanted: Variant = null if name.ends_with(".set") else given.pop_back()
		log.messages.clear()
		var actual: Variant = runner.call_case(functions[name], given)
		if not equal(actual, wanted) or log.messages.size() != 1:
			failed += 1
			print("%s: expected %s and one error, got %s, %s" % [name, wanted, actual, log.messages])
	var usage: PackedStringArray = runner.usage("cave")
	if usage != USAGE:
		failed += 1
		print("usage: expected %s, got %s" % [USAGE, usage])
	print("writes: %d, exact constants: %d, StringName orders: %d, usage lines: %d, refused calls: %d, failed: %d" % [writes.size(), constants, orders, usage.size(), refused.size(), failed])
	print("EXTRA ", "PASS" if failed == 0 else "FAIL")
	runner = null
	kept.clear()
	return 0 if failed == 0 else 1


func equal(actual: Variant, expected: Variant) -> bool:
	return typeof(actual) == typeof(expected) and actual == expected and var_to_str(describe(actual)) == var_to_str(describe(expected))
