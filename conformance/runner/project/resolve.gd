extends "res://oracle.gd"

const MUST_FAIL: PackedStringArray = [
	"utility\t\tsin\t\t1\t",
	"utility\t\tno_such_function\t\t2140049587\t",
	"method\tVector2\tlength\t\t1\t",
	"method\tVector2\tno_such_method\t\t466405837\t",
	"constructor\tVector2\t\t99\t\t",
	"destructor\tVector2\t\t\t\t",
	"operator\tVector2\t%\t12\t\tColor",
	"class_method\tNode\tget_child\t\t1\t",
	"class_method\tNoSuchClass\tget_child\t\t541253412\t",
]


func run(paths: PackedStringArray) -> int:
	if paths.size() != 2:
		printerr("usage: resolve.gd -- <resolve.tsv> <resolved.tsv>")
		return 2
	var source := FileAccess.get_file_as_string(paths[0])
	var output := FileAccess.open(paths[1], FileAccess.WRITE)
	if source.is_empty() or output == null:
		printerr("cannot open %s or %s" % [paths[0], paths[1]])
		return 2
	var runner := BloodRunner.new()
	var found := {}
	var totals := {}
	var problems := 0
	output.store_line("id\tstatus")
	for line in source.trim_suffix("\n").split("\n").slice(1):
		var row := line.split("\t")
		log.messages.clear()
		var is_valid := runner.resolve(line)
		output.store_line("%s\t%s" % [row[0], "ok" if is_valid else "missing"])
		totals[row[1]] = totals.get(row[1], 0) + 1
		found[row[1]] = found.get(row[1], 0) + int(is_valid)
		if not is_valid or log.messages:
			problems += 1
			print("%s: %s: %s" % [row[0], "resolved" if is_valid else "missing", "; ".join(log.messages)])
	output.close()
	for group in totals:
		print("%s: %d of %d resolved" % [group, found[group], totals[group]])
	var refused := 0
	for line in MUST_FAIL:
		refused += int(not runner.resolve("control\t" + line))
	print("wrong lookups refused: %d of %d" % [refused, MUST_FAIL.size()])
	print("RESOLVE ", "PASS" if problems == 0 and not totals.is_empty() and refused == MUST_FAIL.size() else "FAIL")
	return 0 if problems == 0 and not totals.is_empty() and refused == MUST_FAIL.size() else 1
