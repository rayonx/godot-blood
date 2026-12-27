extends "res://class_oracle.gd"

const WRONG_CLASS := "Blood could not cast an input to its class"

var runner := ClassRunner.new()
var calls := {}
var makes := {}


func _initialize() -> void:
	OS.add_logger(log)
	print("Godot process: ", OS.get_process_id())
	for line in FileAccess.get_file_as_string("res://calls.tsv").trim_suffix("\n").split("\n").slice(1):
		var row := line.split("\t")
		(calls if row[0] == "call" else makes)[row[1]] = int(row[2])
	await process_frame
	var code := await run(OS.get_cmdline_user_args())
	runner = null
	quit(code)


func call_case(row: PackedStringArray, target: Object, arguments: Array, reads: Array) -> Array:
	var out := []
	if not call_blood("%s.%s" % [row[2], row[3]], target, arguments, out):
		return []
	flush(target)
	for read: String in reads:
		var cells := read.split(" ")
		if not call_blood(cells[0], target, given_values(cells, arguments), out):
			return []
	return out


func call_blood(name: String, target: Object, arguments: Array, out: Array) -> bool:
	var inputs: Array = [target]
	inputs.append_array(arguments)
	var result: Variant = runner.call_engine(calls[name], inputs)
	if result is String and result == WRONG_CLASS:
		log.messages.append(WRONG_CLASS)
		return false
	out.append(result)
	return true


func create_target(text: String) -> Object:
	return runner.make(makes[text.substr(1)]) if text.begins_with("@") else super(text)


func create(type: String) -> Object:
	if type not in makes:
		return super(type)
	var object: Object = runner.make(makes[type])
	if object != null:
		made.append(object)
	return object
