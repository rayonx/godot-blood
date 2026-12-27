extends "res://call.gd"

const ROUNDS := 20


func run(paths: PackedStringArray) -> int:
	for name in FileAccess.get_file_as_string("res://case_functions.tsv").trim_suffix("\n").split("\n"):
		functions[name] = functions.size()
	var checked := 0
	var leaking := 0
	for line in FileAccess.get_file_as_string(paths[0]).trim_suffix("\n").split("\n").slice(1):
		var row := line.split("\t")
		for i in row.size():
			row[i] = unescape(row[i])
		if row[8] == "none":
			continue
		checked += 1
		repeat(row)
		var grown := repeat(row)
		if grown > 0:
			grown = repeat(row)
		if grown > 0:
			leaking += 1
			print("%s: %d bytes leaked in %d rounds" % [row[0], grown, ROUNDS])
	print("leaks: %d cases checked, %d leaking" % [checked, leaking])
	print("LEAKS ", "PASS" if leaking == 0 else "FAIL")
	runner = null
	kept.clear()
	return 0 if leaking == 0 else 1


func repeat(row: PackedStringArray) -> int:
	kept.clear()
	log.messages.clear()
	var before := OS.get_static_memory_usage()
	for i in ROUNDS:
		run_case(row)
		kept.clear()
		log.messages.clear()
	return OS.get_static_memory_usage() - before
