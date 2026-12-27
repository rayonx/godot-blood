extends SceneTree

const CALLS := 1_000_000

class ScriptProbe extends RefCounted:
	func add(a: int, b: int) -> int:
		return a + b

func _init() -> void:
	var blood := BloodProbe.new()
	var script := ScriptProbe.new()
	var untyped: Variant = blood
	for round in 5:
		var start := Time.get_ticks_usec()
		for i in CALLS:
			pass
		var empty := Time.get_ticks_usec() - start
		var total := 0
		start = Time.get_ticks_usec()
		for i in CALLS:
			total += blood.add(i, 1)
		var blood_time := Time.get_ticks_usec() - start
		start = Time.get_ticks_usec()
		for i in CALLS:
			total -= script.add(i, 1)
		var script_time := Time.get_ticks_usec() - start
		start = Time.get_ticks_usec()
		for i in CALLS:
			total += untyped.add(i, 1)
		var untyped_time := Time.get_ticks_usec() - start
		print("ns per call: blood %.1f  gdscript %.1f  blood untyped %.1f  empty loop %.1f  check %d" % [blood_time / 1000.0, script_time / 1000.0, untyped_time / 1000.0, empty / 1000.0, total])
	quit()
