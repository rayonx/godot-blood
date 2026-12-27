extends "res://oracle.gd"

const EXPECTED := {
	"count_references": "1 2 1 true",
	"returned_references": "2 3 true true true",
	"casts": "true false 2 1 true",
	"inherited_calls": "1 score 12.5 1.0 2.0 true",
	"variadic_calls": "3 true false",
	"static_calls": "4 3 1.0 0.0 true",
	"wide_arguments": "4.0 6.0 1 3.0 5",
	"null_calls": "0 0 0",
	"free_counted": "1",
}
const EXPECTED_MESSAGES := {"null_calls": 3, "free_counted": 1}
const TIMED_CALLS := 1000000

var runner := ClassRunner.new()
var problems := 0


func run(_paths: PackedStringArray) -> int:
	for name: String in EXPECTED:
		log.messages.clear()
		var got: String = runner.call(name, 0)
		require(got == EXPECTED[name], "%s: expected %s, got %s" % [name, EXPECTED[name], got])
		require(log.messages.size() == EXPECTED_MESSAGES.get(name, 0), "%s: messages %s" % [name, log.messages])
	log.messages.clear()
	check_makes()
	runner.repeat(20)
	var before := OS.get_static_memory_usage()
	runner.repeat(200)
	require(OS.get_static_memory_usage() == before, "%d bytes leaked in 200 rounds" % (OS.get_static_memory_usage() - before))
	print("one Node2D.set_position from Blood: %.0f ns" % (runner.time_calls(TIMED_CALLS) * 1000.0 / TIMED_CALLS))
	runner = null
	print("CLASS CHECKS ", "PASS" if problems == 0 else "FAIL")
	return 0 if problems == 0 else 1


func check_makes() -> void:
	var counted := 0
	var singletons := 0
	var absent: PackedStringArray = []
	var creatable := {}
	for line in FileAccess.get_file_as_string("res://class_cases.tsv").split("\n"):
		var row := line.split("\t")
		if row.size() > 1 and row[1] == "create":
			creatable[row[9]] = true
	for line in FileAccess.get_file_as_string("res://calls.tsv").trim_suffix("\n").split("\n").slice(1):
		var row := line.split("\t")
		if row[0] != "make":
			continue
		if row[3] == "singleton":
			var singleton: Object = Engine.get_singleton(row[1])
			require(is_same(runner.make(int(row[2])), singleton), "%s: wrong singleton" % row[1])
			if singleton == null:
				absent.append(row[1])
			else:
				singletons += 1
		elif row[1] in creatable and ClassDB.is_parent_class(row[1], &"RefCounted"):
			check_counted(row)
			counted += 1
	print("reference-counted classes made and freed: %d" % counted)
	print("singletons read: %d, only in the editor: %s" % [singletons, ", ".join(absent)])


func check_counted(row: PackedStringArray) -> void:
	var made: RefCounted = runner.make(int(row[2]))
	var id := made.get_instance_id()
	require(made.get_reference_count() == 1, "%s: %d references" % [row[1], made.get_reference_count()])
	made = null
	require(not is_instance_id_valid(id), "%s: not freed" % row[1])


func require(is_right: bool, problem: String) -> void:
	if not is_right:
		problems += 1
		print(problem)
