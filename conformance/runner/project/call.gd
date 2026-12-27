extends "res://oracle.gd"

var runner := BloodRunner.new()
var functions := {}


func run(paths: PackedStringArray) -> int:
	for name in FileAccess.get_file_as_string("res://case_functions.tsv").trim_suffix("\n").split("\n"):
		functions[name] = functions.size()
	var status := super(paths)
	runner = null
	kept.clear()
	print("CALL ", "PASS" if status == 0 else "FAIL")
	return status


func run_case(row: PackedStringArray) -> Array:
	var types := row[7].split(",", false)
	var given := [null]
	if row[9]:
		given[0] = parse(row[9], null)
		if not matches(given[0], row[2]):
			return ["error", "target is not a %s: %s" % [row[2], row[9]]]
	for i in range(10, row.size()):
		var value: Variant = parse(row[i], given[0])
		if not matches(value, types[i - 10]):
			return ["error", "argument %d is not a %s: %s" % [i - 10, types[i - 10], row[i]]]
		kept.append(value)
		given.append(value.get_instance_id() if types[i - 10] == "Object" else value)
	var function := row[0].left(row[0].rfind("."))
	if not function in functions:
		return ["error", "no Blood function for " + function]
	log.messages.clear()
	seed(RANDOM_SEED)
	var result: Variant = runner.call_case(functions[function], given)
	if row[8] == "none":
		return ["ran", ""]
	return ["ok", var_to_str(observed(row[8], result, given[0]))]
