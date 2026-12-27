extends "res://class_oracle.gd"

const READS_NOTHING := "unchanged"
const LEAVES_CHANGED := "changes a singleton in a way that cannot be undone"

var chains := {}
var getters := {}


func run(paths: PackedStringArray) -> int:
	for line in FileAccess.get_file_as_string(paths[0].get_base_dir().path_join("reads.tsv")).trim_suffix("\n").split("\n"):
		var cells := line.split("\t")
		getters.get_or_add(cells[0], []).append("%s.%s" % [cells[0], cells[1]])
	return await super(paths)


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
	var is_reading := row[8] == READS_NOTHING
	var paired := [] if is_reading else Array(row[8].split(";", false))
	var reads: Array = [] if is_reading else paired + plain_reads(target).filter(func(read: String) -> bool: return read not in paired)
	flush(target)
	var before := snapshot(target, reads, arguments)
	log.messages.clear()
	remember(row, target, arguments, paired)
	log.messages.clear()
	seed(RANDOM_SEED)
	var out := call_case(row, target, arguments, [])
	keep_result(target, row[3], out[0] if out else null)
	if out.is_empty() or log.messages:
		return ["error", "errors when called: " + "; ".join(log.messages)]
	if row[9] and not is_instance_valid(target):
		return ["ok", var_to_str(describe(out[0])) + "\n"]
	var after := snapshot(target, reads, arguments)
	var changed: PackedStringArray = []
	for i in reads.size():
		if after[i] != before[i] and after[i] != null:
			changed.append(reads[i])
	log.messages.clear()
	var result := var_to_str(describe(out[0]))
	if row[9].begins_with("@") and not is_reading:
		out.clear()
		undo()
		flush(target)
		var plain := plain_reads(target)
		var last := snapshot(target, plain, [])
		for i in plain.size():
			if last[i] != before[reads.find(plain[i])]:
				return ["error", LEAVES_CHANGED]
	log.messages.clear()
	return ["ok", result + "\n" + ";".join(changed)]


func plain_reads(target: Object) -> Array:
	if target == null:
		return []
	var type := target.get_class()
	if type not in chains:
		var found := []
		var name := type
		while name:
			found.append_array(getters.get(name, []))
			name = ClassDB.get_parent_class(name)
		chains[type] = found
	return chains[type]


func snapshot(target: Object, reads: Array, arguments: Array) -> Array:
	var seen := []
	for read: String in reads:
		log.messages.clear()
		var value: Variant = read_value(target, read, arguments)
		seen.append(null if log.messages else var_to_str(describe(value)))
	return seen
