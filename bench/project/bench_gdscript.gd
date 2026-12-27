extends RefCounted


func nearest(ticks: int) -> int:
	var n: int = 1000
	var x := PackedInt64Array()
	x.resize(n)
	var y := PackedInt64Array()
	y.resize(n)
	var s: int = 42
	for i in n:
		s = (s * 1103515245 + 12345) % 2147483648
		x[i] = s % 10000
		s = (s * 1103515245 + 12345) % 2147483648
		y[i] = s % 10000
	var acc: int = 0
	for t in ticks:
		for i in n:
			var best: int = 9000000000000
			var xi: int = x[i]
			var yi: int = y[i]
			for j in n:
				if i != j:
					var dx: int = xi - x[j]
					var dy: int = yi - y[j]
					var d: int = dx * dx + dy * dy
					if d < best:
						best = d
			acc += best
		for i in n:
			x[i] = (x[i] + (i % 7) - 3 + 10000) % 10000
			y[i] = (y[i] + (i % 5) - 2 + 10000) % 10000
	return acc


func nodes(parent: Node, count: int, frames: int) -> int:
	var children: Array[Node2D] = []
	children.resize(count)
	for i in count:
		var node := Node2D.new()
		parent.add_child(node)
		children[i] = node
	for frame in frames:
		for i in count:
			var x: float = (i * 31 + frame * 17) % 1920
			var y: float = (i * 17 + frame * 31) % 1080
			children[i].position = Vector2(x, y)
	var acc: int = 0
	for node in children:
		var p := node.position
		acc = (acc * 31 + int(p.x) * 1080 + int(p.y)) % 2147483647
	return acc


func bulk(count: int, frames: int) -> int:
	var polygon := Polygon2D.new()
	for frame in frames:
		var points := PackedVector2Array()
		points.resize(count)
		for i in count:
			var x: float = (i * 31 + frame * 17) % 1920
			var y: float = (i * 17 + frame * 31) % 1080
			points[i] = Vector2(x, y)
		polygon.polygon = points
	var acc: int = 0
	for p in polygon.polygon:
		acc = (acc * 31 + int(p.x) * 1080 + int(p.y)) % 2147483647
	polygon.free()
	return acc
