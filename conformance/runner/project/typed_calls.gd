extends RefCounted


static func call_typed(runner: BloodRunner, type: String, value: Variant) -> Variant:
	match type:
		"Nil":
			var typed: Variant = value
			return runner.echo_nil(typed)
		"bool":
			var typed: bool = value
			return runner.echo_bool(typed)
		"int":
			var typed: int = value
			return runner.echo_int(typed)
		"float":
			var typed: float = value
			return runner.echo_float(typed)
		"String":
			var typed: String = value
			return runner.echo_string(typed)
		"Vector2":
			var typed: Vector2 = value
			return runner.echo_vector2(typed)
		"Vector2i":
			var typed: Vector2i = value
			return runner.echo_vector2i(typed)
		"Rect2":
			var typed: Rect2 = value
			return runner.echo_rect2(typed)
		"Rect2i":
			var typed: Rect2i = value
			return runner.echo_rect2i(typed)
		"Vector3":
			var typed: Vector3 = value
			return runner.echo_vector3(typed)
		"Vector3i":
			var typed: Vector3i = value
			return runner.echo_vector3i(typed)
		"Transform2D":
			var typed: Transform2D = value
			return runner.echo_transform2d(typed)
		"Vector4":
			var typed: Vector4 = value
			return runner.echo_vector4(typed)
		"Vector4i":
			var typed: Vector4i = value
			return runner.echo_vector4i(typed)
		"Plane":
			var typed: Plane = value
			return runner.echo_plane(typed)
		"Quaternion":
			var typed: Quaternion = value
			return runner.echo_quaternion(typed)
		"AABB":
			var typed: AABB = value
			return runner.echo_aabb(typed)
		"Basis":
			var typed: Basis = value
			return runner.echo_basis(typed)
		"Transform3D":
			var typed: Transform3D = value
			return runner.echo_transform3d(typed)
		"Projection":
			var typed: Projection = value
			return runner.echo_projection(typed)
		"Color":
			var typed: Color = value
			return runner.echo_color(typed)
		"StringName":
			var typed: StringName = value
			return runner.echo_stringname(typed)
		"NodePath":
			var typed: NodePath = value
			return runner.echo_nodepath(typed)
		"RID":
			var typed: RID = value
			return runner.echo_rid(typed)
		"Callable":
			var typed: Callable = value
			return runner.echo_callable(typed)
		"Signal":
			var typed: Signal = value
			return runner.echo_signal(typed)
		"Dictionary":
			var typed: Dictionary = value
			return runner.echo_dictionary(typed)
		"Array":
			var typed: Array = value
			return runner.echo_array(typed)
		"PackedByteArray":
			var typed: PackedByteArray = value
			return runner.echo_packedbytearray(typed)
		"PackedInt32Array":
			var typed: PackedInt32Array = value
			return runner.echo_packedint32array(typed)
		"PackedInt64Array":
			var typed: PackedInt64Array = value
			return runner.echo_packedint64array(typed)
		"PackedFloat32Array":
			var typed: PackedFloat32Array = value
			return runner.echo_packedfloat32array(typed)
		"PackedFloat64Array":
			var typed: PackedFloat64Array = value
			return runner.echo_packedfloat64array(typed)
		"PackedStringArray":
			var typed: PackedStringArray = value
			return runner.echo_packedstringarray(typed)
		"PackedVector2Array":
			var typed: PackedVector2Array = value
			return runner.echo_packedvector2array(typed)
		"PackedVector3Array":
			var typed: PackedVector3Array = value
			return runner.echo_packedvector3array(typed)
		"PackedColorArray":
			var typed: PackedColorArray = value
			return runner.echo_packedcolorarray(typed)
		"PackedVector4Array":
			var typed: PackedVector4Array = value
			return runner.echo_packedvector4array(typed)
		"Variant":
			return runner.echo_variant(value)
	return null
