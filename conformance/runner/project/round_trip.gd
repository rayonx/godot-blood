extends "res://oracle.gd"

const TypedCalls := preload("res://typed_calls.gd")
const LEAK_ROUNDS := 100

var runner := BloodRunner.new()


func run(_paths: PackedStringArray) -> int:
	var lines := FileAccess.get_file_as_string("res://samples.tsv").trim_suffix("\n").split("\n").slice(1)
	var types := {}
	var failed := {}
	for line in lines:
		var row := line.split("\t")
		if not row[0] in types:
			types[row[0]] = {"samples": 0, "checks": 0}
		types[row[0]].samples += 1
		log.messages.clear()
		var results := check(row[0], row[1], parse(row[2], null))
		for path in results:
			types[row[0]].checks += 1
			if not results[path]:
				failed[row[0]] = true
				print("%s: %s failed for %s" % [row[0], path, row[2]])
		var grown := memory_growth(row[0], row[2])
		types[row[0]].checks += 1
		if grown != 0:
			failed[row[0]] = true
			print("%s: %d bytes leaked in %d rounds of %s" % [row[0], grown, LEAK_ROUNDS, row[2]])
		if log.messages:
			failed[row[0]] = true
			print("%s: engine message for %s: %s" % [row[0], row[2], "; ".join(log.messages)])
	kept.clear()
	for type in types:
		print("%s: %s, %d samples, %d checks" % [type, "fail" if type in failed else "pass", types[type].samples, types[type].checks])
	var builtins := types.size() - 1
	var passed := builtins
	for type in failed:
		passed -= int(type != "Variant")
	print("round trip: %d of %d builtin types pass, Variant %s" % [passed, builtins, "fails" if "Variant" in failed else "passes"])
	var ok := failed.is_empty() and builtins == 38
	print("ROUND TRIP ", "PASS" if ok else "FAIL")
	runner = null
	return 0 if ok else 1


func check(type: String, members: String, value: Variant) -> Dictionary:
	var name := type.to_lower()
	var results := {
		"typed call": equal(TypedCalls.call_typed(runner, type, value), value),
		"dynamic call": equal(runner.call("echo_" + name, value), value),
	}
	if type != "Variant":
		results["sample type"] = matches(value, type)
		results["through Variant"] = equal(runner.call("convert_" + name, value), value)
	var source: Variant = value.transposed() if type == "Basis" else value
	for member in members.split(",", false):
		var parts := member.split(":")
		results["member " + parts[1]] = equal(runner.call("member_%s_%s" % [name, parts[0]], value), source[parts[1]])
	return results


func memory_growth(type: String, sample: String) -> int:
	call_repeatedly(type, sample)
	var before := OS.get_static_memory_usage()
	call_repeatedly(type, sample)
	return OS.get_static_memory_usage() - before


func call_repeatedly(type: String, sample: String) -> void:
	var name := type.to_lower()
	for i in LEAK_ROUNDS:
		var value: Variant = parse(sample, null)
		TypedCalls.call_typed(runner, type, value)
		runner.call("echo_" + name, value)
		if type != "Variant":
			runner.call("convert_" + name, value)
		value = null
		kept.clear()


func equal(actual: Variant, expected: Variant) -> bool:
	return typeof(actual) == typeof(expected) and actual == expected and var_to_str(describe(actual)) == var_to_str(describe(expected))
