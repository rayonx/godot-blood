extends SceneTree

const CLASSES: Dictionary[String, String] = {
	"rust_gdext": "BenchRust",
	"blood_binding": "BenchBlood",
}


func _initialize() -> void:
	var variant := OS.get_cmdline_user_args()[0]
	var bench: Object
	if variant == "gdscript":
		bench = preload("res://bench_gdscript.gd").new()
	else:
		var extension := "res://%s.gdextension" % variant
		if FileAccess.file_exists(extension):
			GDExtensionManager.load_extension(extension)
		var type_name := CLASSES[variant]
		if not ClassDB.class_exists(type_name):
			print("SKIP %s class %s is not registered" % [variant, type_name])
			quit()
			return
		bench = ClassDB.instantiate(type_name)
	var parent := Node.new()
	root.add_child(parent)
	measure(variant, "nearest", bench.nearest.bind(20))
	measure(variant, "nodes", bench.nodes.bind(parent, 10000, 200))
	measure(variant, "bulk", bench.bulk.bind(10000, 200))
	parent.free()
	if not bench is RefCounted:
		bench.free()
	quit()


func measure(variant: String, workload: String, body: Callable) -> void:
	var start := Time.get_ticks_usec()
	var checksum: int = body.call()
	var elapsed := (Time.get_ticks_usec() - start) / 1000.0
	print("BENCH %s %s %d %.3f" % [variant, workload, checksum, elapsed])
