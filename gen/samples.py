def quote(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def quoted(*texts):
    return [quote(text) for text in texts]


OBJECT = 'Object(RefCounted,"script":null)'
BYTES_48 = "PackedByteArray(" + ", ".join(str((i * 37 + 5) % 256) for i in range(48)) + ")"
ENCODED_INT = "PackedByteArray(2, 0, 0, 0, 7, 0, 0, 0, 4, 0, 0, 0, 5, 0, 0, 0, 104, 101, 108, 108, 111, 0, 0, 0)"
UNIT_QUATERNIONS = ["Quaternion(0, 0, 0, 1)", "Quaternion(0.5, 0.5, 0.5, 0.5)", "Quaternion(0.6, 0, 0, 0.8)"]
ROTATIONS = [
    "Basis(1, 0, 0, 0, 1, 0, 0, 0, 1)",
    "Basis(0, -1, 0, 1, 0, 0, 0, 0, 1)",
    "Basis(1, 0, 0, 0, 0, -1, 0, 1, 0)",
]
PERSPECTIVE = "Projection(1.5, 0, 0, 0, 0, 2, 0, 0, 0, 0, -1.25, -1, 0, 0, -2.25, 0)"
ORTHOGONAL = "Projection(0.5, 0, 0, 0, 0, 0.25, 0, 0, 0, 0, -0.125, 0, 0, 0, -1.5, 1)"

TARGETS = {
    "Nil": ["null"],
    "bool": ["true", "false"],
    "int": ["0", "1", "-7"],
    "float": ["0.0", "0.5", "-2.25"],
    "String": quoted("", "hello World", "héllo wörld ✓", "res://some dir/Node2D_file.tar.gz"),
    "Vector2": ["Vector2(0, 0)", "Vector2(3, -4)", "Vector2(0.5, 2.25)"],
    "Vector2i": ["Vector2i(0, 0)", "Vector2i(3, -4)", "Vector2i(-7, 12)"],
    "Rect2": ["Rect2(0, 0, 0, 0)", "Rect2(1, 2, 3.5, 4)", "Rect2(-1.5, 0, 4, 2.25)"],
    "Rect2i": ["Rect2i(0, 0, 0, 0)", "Rect2i(1, 2, 3, 4)", "Rect2i(-1, 0, 4, 7)"],
    "Vector3": ["Vector3(0, 0, 0)", "Vector3(1, -2, 3)", "Vector3(0.5, 2.25, -1.75)"],
    "Vector3i": ["Vector3i(0, 0, 0)", "Vector3i(1, -2, 3)", "Vector3i(-7, 12, 5)"],
    "Transform2D": [
        "Transform2D(1, 0, 0, 1, 0, 0)",
        "Transform2D(0, 1, -1, 0, 3, -4)",
        "Transform2D(2, 0.5, -0.25, 1.5, 10, 20)",
    ],
    "Vector4": ["Vector4(0, 0, 0, 0)", "Vector4(1, -2, 3, 4)", "Vector4(0.5, 2.25, -1.75, 8)"],
    "Vector4i": ["Vector4i(0, 0, 0, 0)", "Vector4i(1, -2, 3, 4)", "Vector4i(-7, 12, 5, 9)"],
    "Plane": ["Plane(0, 1, 0, 0)", "Plane(1, 0, 0, 2.5)", "Plane(0, 0.6, 0.8, -3)"],
    "Quaternion": UNIT_QUATERNIONS,
    "AABB": ["AABB(0, 0, 0, 0, 0, 0)", "AABB(1, 2, 3, 4, 5, 6.5)", "AABB(-1, -1.5, 0, 4, 5, 6)"],
    "Basis": [*ROTATIONS, "Basis(2, 0, 0.5, 0, 3, 0, 0.25, 0, 4)"],
    "Transform3D": [
        "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0)",
        "Transform3D(0, -1, 0, 1, 0, 0, 0, 0, 1, 1, -2, 3)",
        "Transform3D(2, 0, 0.5, 0, 3, 0, 0.25, 0, 4, 0.5, 6, 7)",
    ],
    "Projection": ["Projection(1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1)", PERSPECTIVE, ORTHOGONAL],
    "Color": ["Color(0, 0, 0, 1)", "Color(0.25, 0.5, 0.75, 1)", "Color(1, 0.2, 0.1, 0.5)"],
    "NodePath": ["NodePath(%s)" % quote(p) for p in ("", "Main/Child:position:x", "/root/Ünit")],
    "RID": ["RID()", "RID(5)", "RID(42)"],
    "Callable": [
        "Callable()",
        "@callable has [1, 3]",
        f"@callable is_class {OBJECT}",
    ],
    "Signal": [
        "Signal()",
        f"@signal script_changed {OBJECT}",
        f"@connected property_list_changed get_class {OBJECT}",
    ],
    "Dictionary": [
        "{}",
        '{"a": 1, 2: "b"}',
        '{"x": {"y": [1, 2.5]}, "a": null}',
        'Dictionary[String, int]({"b": 2, "a": 1})',
    ],
    "Array": ["[]", '[3, 1, 2, 1]', '["b", 2.5, null, [1, "x"]]', "Array[int]([5, -7, 0])"],
    "PackedByteArray": ["PackedByteArray()", "PackedByteArray(3, 1, 200, 1)", BYTES_48],
    "PackedInt32Array": ["PackedInt32Array()", "PackedInt32Array(3, 1, -7, 1)", "PackedInt32Array(2147483647, 0, -2147483648)"],
    "PackedInt64Array": ["PackedInt64Array()", "PackedInt64Array(3, 1, -7, 1)", "PackedInt64Array(9007199254740993, 0, -5000000000)"],
    "PackedFloat32Array": ["PackedFloat32Array()", "PackedFloat32Array(0.5, 1, -2.25, 1)", "PackedFloat32Array(0.1, 1000000, 0)"],
    "PackedFloat64Array": ["PackedFloat64Array()", "PackedFloat64Array(0.5, 1, -2.25, 1)", "PackedFloat64Array(0.1, 1e+100, 0)"],
    "PackedStringArray": ["PackedStringArray()", 'PackedStringArray("b", "o", "", "o")', 'PackedStringArray("héllo", "✓", "a b")'],
    "PackedVector2Array": ["PackedVector2Array()", "PackedVector2Array(3, -4, 0, 0, 0.5, 2.25, 0, 0)", "PackedVector2Array(1, 1, -1, 2, 7, 8)"],
    "PackedVector3Array": ["PackedVector3Array()", "PackedVector3Array(1, -2, 3, 0, 0, 0, 0.5, 2.25, -1.75, 0, 0, 0)", "PackedVector3Array(1, 1, 1, -1, 2, 7, 8, 9, 10)"],
    "PackedColorArray": ["PackedColorArray()", "PackedColorArray(0.25, 0.5, 0.75, 1, 0, 0, 0, 1, 1, 0.2, 0.1, 0.5)", "PackedColorArray(1, 1, 1, 1, 0, 0, 0, 1, 0.5, 0.5, 0.5, 0)"],
    "PackedVector4Array": ["PackedVector4Array()", "PackedVector4Array(1, -2, 3, 4, 0, 0, 0, 0, 0.5, 2.25, -1.75, 8)", "PackedVector4Array(1, 1, 1, 1, -1, 2, 7, 8, 9, 10, 11, 12)"],
    "Object": [OBJECT],
}
TARGETS["StringName"] = ["&" + text for text in TARGETS["String"]]

ARGUMENTS = {
    **TARGETS,
    "String": quoted("", "o", "hé", "res://"),
    "StringName": ['&""', '&"a"', '&"has"'],
    "Variant": ["1", '"a"', "null", "7", "2.5", "Vector2(0.5, 2.25)", '[1, "x"]'],
}

NAMED_ARGUMENTS = {
    ("int", "index"): ["0", "1", "2"],
    ("int", "at_index"): ["0", "1", "2"],
    ("int", "position"): ["0", "1", "2"],
    ("int", "byte_offset"): ["0", "1", "8"],
    ("int", "idx"): ["0", "1", "2"],
    ("int", "begin"): ["0", "1", "-2"],
    ("int", "end"): ["2147483647", "2", "-1"],
    ("int", "from"): ["0", "1", "-1"],
    ("int", "new_size"): ["0", "2", "6"],
    ("int", "size"): ["0", "2", "6"],
    ("int", "side"): ["0", "1", "3"],
    ("int", "plane"): ["0", "3", "5"],
    ("int", "order"): ["2", "0", "5"],
    ("int", "deep_subresources_mode"): ["1", "0", "2"],
    ("int", "recursion_count"): ["0", "1", "2"],
    ("int", "step"): ["1", "3", "2"],
    ("float", "weight"): ["0.5", "0.25", "1.0"],
    ("float", "step"): ["0.0", "0.5", "2.0"],
    ("float", "tolerance"): ["0.00001", "0.5", "3.0"],
    ("Vector2", "n"): ["Vector2(1, 0)", "Vector2(0, -1)", "Vector2(0.6, 0.8)"],
    ("Vector2", "line"): ["Vector2(1, 0)", "Vector2(0, -1)", "Vector2(0.6, 0.8)"],
    ("Vector3", "n"): ["Vector3(1, 0, 0)", "Vector3(0, -1, 0)", "Vector3(0, 0.6, 0.8)"],
    ("Vector3", "axis"): ["Vector3(1, 0, 0)", "Vector3(0, -1, 0)", "Vector3(0, 0.6, 0.8)"],
    ("Vector3", "dir"): ["Vector3(0, -1, 0)", "Vector3(1, 0, 0)", "Vector3(0, 0.6, 0.8)"],
    ("Vector3", "up"): ["Vector3(0, 1, 0)"],
    ("Vector3", "target"): ["Vector3(1, 0, 0)", "Vector3(4, 1, -2)", "Vector3(-1, 0.5, 7)"],
    ("Basis", "to"): ROTATIONS,
    ("Callable", "method"): ["@callable has [1, 3]"],
}

NEEDS_ELEMENTS = {"front", "back", "pick_random", "max", "min", "pop_back", "pop_front"}
NEEDS_ELEMENTS_ARGUMENTS = {"index", "at_index", "position", "byte_offset", "idx"}

NUMERIC = [("1",), ("-2.5",), ("Vector2(0.5, -2.25)",), ("Vector3i(1, -2, 3)",), ("Vector4(0.5, 2.25, -1.75, 8)",)]
RANGED = [("5", "0", "3"), ("-2.5", "-1.0", "1.0"), ("2.75", "0.5", "2.0")]
COMPARED = [("1", "3", "2"), ("-2.5", "0"), ("0.5", "2.25", "-7", "4")]
PRINTED = [('"x"', "1", "2.5"), ("null",)]
CONVERTIBLE = ["null", "-7", "0.1", quote("héllo ✓"), '{"a": [1, Vector2(0.5, 2)]}', 'Array[int]([1, 2])', "Color(0.25, 0.5, 0.75, 1)"]

UTILITY_ARGUMENTS = {
    **{name: NUMERIC for name in ("floor", "ceil", "round", "abs", "sign")},
    **{name: COMPARED for name in ("max", "min")},
    **{name: [(t,) for t in CONVERTIBLE] for name in ("typeof", "var_to_str", "var_to_bytes", "var_to_bytes_with_objects", "hash")},
    **{
        name: PRINTED
        for name in ("print", "print_rich", "printerr", "printt", "prints", "printraw", "print_verbose", "push_error", "push_warning")
    },
    "asin": [("0.0",), ("0.5",), ("-1.0",)],
    "acos": [("0.0",), ("0.5",), ("-1.0",)],
    "acosh": [("1.0",), ("2.25",), ("0.5",)],
    "atanh": [("0.0",), ("0.5",), ("-0.75",)],
    "sqrt": [("0.0",), ("2.25",), ("3.0",)],
    "log": [("1.0",), ("0.5",), ("10.0",)],
    "linear_to_db": [("1.0",), ("0.5",), ("10.0",)],
    "fmod": [("7.5", "2.0"), ("-7.5", "2.0"), ("0.0", "3.5")],
    "fposmod": [("7.5", "2.0"), ("-7.5", "2.0"), ("0.0", "3.5")],
    "posmod": [("7", "3"), ("-7", "3"), ("0", "5")],
    "snapped": [("7", "3"), ("-2.3", "0.5"), ("Vector2(1.3, 2.8)", "Vector2(0.5, 0.25)"), ("Vector3i(4, 5, 6)", "Vector3i(3, 3, 3)")],
    "snappedi": [("7.4", "3"), ("-2.3", "2"), ("0.0", "1")],
    "is_nan": [("nan",), ("inf",), ("0.5",)],
    "is_inf": [("nan",), ("inf",), ("-inf",), ("0.5",)],
    "is_finite": [("nan",), ("inf",), ("0.5",)],
    "is_equal_approx": [("0.5", "0.5"), ("0.1", "0.10000001"), ("0.5", "-2.25")],
    "is_zero_approx": [("0.0",), ("0.000001",), ("0.5",)],
    "ease": [("0.5", "2.0"), ("0.25", "-2.25"), ("0.5", "0.5"), ("0.5", "0.0")],
    "step_decimals": [("0.5",), ("0.001",), ("3.0",)],
    "lerp": [("0.0", "10.0", "0.25"), ("Vector2(0, 1)", "Vector2(10, 5)", "0.5"), ("Color(0, 0, 0, 1)", "Color(1, 0.5, 0.25, 0)", "0.75")],
    "inverse_lerp": [("0.0", "10.0", "2.5"), ("-2.0", "2.0", "3.0"), ("5.0", "1.0", "2.0")],
    "remap": [("5.0", "0.0", "10.0", "-1.0", "1.0"), ("0.5", "-2.25", "3.0", "10.0", "0.0"), ("12.0", "0.0", "10.0", "0.0", "1.0")],
    "smoothstep": [("0.0", "1.0", "0.25"), ("-2.0", "4.0", "3.0"), ("0.0", "1.0", "2.0")],
    "move_toward": [("0.0", "10.0", "2.5"), ("5.0", "-5.0", "3.0"), ("1.0", "1.5", "2.0")],
    "rotate_toward": [("0.0", "3.0", "0.5"), ("3.0", "-3.0", "0.1"), ("1.0", "1.5", "2.0")],
    "wrap": RANGED,
    "wrapi": [("5", "0", "3"), ("-7", "-2", "2"), ("1", "0", "4")],
    "wrapf": [("5.5", "0.0", "3.0"), ("-7.25", "-2.0", "2.0"), ("1.0", "0.0", "4.0")],
    "clamp": [*RANGED, ("Vector2(5, -5)", "Vector2(0, 0)", "Vector2(3, 3)")],
    "clampi": [("5", "0", "3"), ("-7", "-2", "2"), ("1", "0", "4")],
    "clampf": [("5.5", "0.0", "3.0"), ("-7.25", "-2.0", "2.0"), ("1.0", "0.0", "4.0")],
    "nearest_po2": [("0",), ("1",), ("100",)],
    "pingpong": [("2.5", "2.0"), ("-1.5", "4.0"), ("7.0", "3.0")],
    "randi_range": [("0", "100"), ("-7", "7"), ("5", "5")],
    "randf_range": [("0.0", "1.0"), ("-2.25", "10.0"), ("2.5", "2.5")],
    "randfn": [("0.0", "1.0"), ("-2.25", "3.0"), ("5.0", "0.0")],
    "weakref": [("null",), (OBJECT,)],
    "type_convert": [("2.75", "2"), ('"12"', "2"), ("Vector2(1.5, 2.5)", "6"), ("[1, 2]", "30"), ("5", "4")],
    "str": [("null",), ('"a"', "1", "2.5"), ("Vector2(0.5, 2)", '["x", 1]', '&"n"')],
    "error_string": [("0",), ("1",), ("31",)],
    "type_string": [("0",), ("5",), ("38",)],
    "str_to_var": [(quote(t),) for t in ("5", "Vector2(1, 2)", '{"a": [1, null]}', "Array[int]([1, 2])")],
    "bytes_to_var": [(ENCODED_INT,), ("PackedByteArray(4, 0, 0, 0, 3, 0, 0, 0, 97, 98, 99, 0)",), ("PackedByteArray(0, 0, 0, 0)",)],
    "bytes_to_var_with_objects": [(ENCODED_INT,), ("PackedByteArray(4, 0, 0, 0, 3, 0, 0, 0, 97, 98, 99, 0)",), ("PackedByteArray(0, 0, 0, 0)",)],
    "instance_from_id": [(f"@id {OBJECT}",), ("0",)],
    "is_instance_id_valid": [(f"@id {OBJECT}",), ("0",), ("1",)],
    "is_instance_valid": [("null",), (OBJECT,)],
    "is_same": [("1", "1"), ("1", "1.0"), ('"a"', '"a"'), ("[1]", "[1]")],
}


def text_cases(targets, *arguments):
    return [(quote(target), *arguments) for target in targets]


COMPARISONS = [(quote(a), quote(b)) for a, b in (("a", "b"), ("File10", "file9"), ("same", "same"), ("_a", ".a"), ("é", "e"))]
SUBSEQUENCES = [(quote(a), quote(b)) for a, b in (("hlo", "hello"), ("HLO", "hello"), ("ax", "hello"), ("", "a"))]
FIND_FORWARD = [(quote("hello World"), quote("o"), "0"), (quote("hello World"), quote("O"), "5"), (quote("héllo ✓"), quote("✓"), "2"), (quote("abc"), quote("zz"), "0")]
FIND_BACKWARD = [(quote("hello World"), quote("o"), "-1"), (quote("hello World"), quote("O"), "5"), (quote("abc"), quote("zz"), "-1")]
COUNTED = [(quote("banana"), quote("an"), "0", "0"), (quote("bANana"), quote("an"), "2", "6"), (quote("abc"), quote("z"), "0", "0")]
MATCHED = [(quote("hello.txt"), quote("*.txt")), (quote("hello.txt"), quote("*.TXT")), (quote("hello"), quote("h?llo")), (quote("hello"), quote("x*"))]
REPLACED = [(quote("hello World"), quote("l"), quote("L")), (quote("hello World"), quote("w"), quote("")), (quote("ååb"), quote("å"), quote("é"))]
SPLIT = [(quote("a,b,,c"), quote(","), "true", "0"), (quote("a,b,,c"), quote(","), "false", "0"), (quote("a,b,,c"), quote(","), "true", "1"), (quote("héy"), quote(""), "true", "0")]
PADDED = [(quote("7"), "3", quote("0")), (quote("héy"), "5", quote(" ")), (quote("long"), "2", quote("x"))]
NAMES = ["hello World", "some_snake_case", "XMLHttpRequest2D", "", "élan vital"]
PATHS = ["res://dir/file.tar.gz", "/abs/path/", "relative/../file", "C:/x/y.txt", ""]
NUMBERS = ["123", "-45", "12.75", "abc", "", "1e3"]
IDENTIFIERS = ["name_1", "1name", "a b", "ünit", ""]
MARKUP = ["", "a<b> & \"q\" 'z'", "héllo\t\n\\"]

STRING_METHODS = {
    **{
        name: COMPARISONS
        for name in ("casecmp_to", "nocasecmp_to", "naturalcasecmp_to", "naturalnocasecmp_to", "filecasecmp_to", "filenocasecmp_to")
    },
    **{name: SUBSEQUENCES for name in ("is_subsequence_of", "is_subsequence_ofn")},
    **{name: FIND_FORWARD for name in ("find", "findn")},
    **{name: FIND_BACKWARD for name in ("rfind", "rfindn")},
    **{name: COUNTED for name in ("count", "countn")},
    **{name: MATCHED for name in ("match", "matchn")},
    **{name: REPLACED for name in ("replace", "replacen")},
    **{name: SPLIT for name in ("split", "rsplit")},
    **{name: PADDED for name in ("lpad", "rpad")},
    **{
        name: text_cases(NAMES)
        for name in ("capitalize", "to_camel_case", "to_pascal_case", "to_snake_case", "to_kebab_case", "to_upper", "to_lower")
    },
    **{
        name: text_cases(PATHS)
        for name in ("get_extension", "get_basename", "is_absolute_path", "is_relative_path", "simplify_path", "get_base_dir", "get_file")
    },
    **{name: text_cases(NUMBERS) for name in ("is_valid_int", "is_valid_float", "to_int", "to_float")},
    **{name: text_cases(IDENTIFIERS) for name in ("is_valid_ascii_identifier", "is_valid_unicode_identifier", "is_valid_identifier")},
    **{name: text_cases(MARKUP) for name in ("c_escape", "json_escape")},
    "substr": [(quote("hello World"), "1", "3"), (quote("héllo"), "1", "-1"), (quote("abc"), "2", "100")],
    "get_slice": [(quote("a,b,c"), quote(","), i) for i in ("0", "2", "3")],
    "get_slicec": [(quote("a,b,c"), "44", i) for i in ("0", "2", "3")],
    "get_slice_count": [(quote("a,b,c"), quote(",")), (quote("abc"), quote(",")), (quote("a::b"), quote("::"))],
    "contains": [(quote("hello World"), quote("World")), (quote("hello World"), quote("world")), (quote("é"), quote("e"))],
    "containsn": [(quote("hello World"), quote("World")), (quote("hello World"), quote("world")), (quote("é"), quote("e"))],
    "similarity": [(quote("hello"), quote("hallo")), (quote("same"), quote("same")), (quote("ab"), quote("xy"))],
    "ends_with": [(quote("hello World"), quote("World")), (quote("hello World"), quote("hello")), (quote("a✓"), quote("✓"))],
    "format": [
        (quote("{name} is {age}"), '{"name": "Bob", "age": 5}', quote("{_}")),
        (quote("{0}-{1}"), '["a", 1]', quote("{_}")),
        (quote("$x"), '{"x": 1.5}', quote("$_")),
    ],
    "replace_char": [(quote("hello"), "108", "76"), (quote("héllo"), "233", "101"), (quote(""), "1", "2")],
    "replace_chars": [(quote("hello"), quote("lo"), "42"), (quote("héllo"), quote("é"), "10003"), (quote("abc"), quote(""), "42")],
    "remove_char": [(quote("hello"), "108"), (quote("héllo"), "233"), (quote("abc"), "122")],
    "remove_chars": [(quote("hello"), quote("lo")), (quote("héllo"), quote("é")), (quote("abc"), quote(""))],
    "repeat": [(quote("ab"), "0"), (quote("ab"), "3"), (quote("é"), "2")],
    "insert": [(quote("hello"), "0", quote("XY")), (quote("hello"), "2", quote("é")), (quote("hello"), "5", quote("!"))],
    "erase": [(quote("hello"), "0", "1"), (quote("hello"), "1", "2"), (quote("héllo"), "3", "10")],
    "split_floats": [(quote("1.5,2,,x"), quote(","), "true"), (quote("1.5,2,,x"), quote(","), "false"), (quote("-7"), quote(","), "true")],
    "join": [(quote(", "), 'PackedStringArray("a", "é", "c")'), (quote(""), 'PackedStringArray("a", "b")'), (quote("-"), "PackedStringArray()")],
    "left": [(quote("héllo"), "0"), (quote("héllo"), "2"), (quote("héllo"), "-1")],
    "right": [(quote("héllo"), "0"), (quote("héllo"), "2"), (quote("héllo"), "-1")],
    "strip_edges": [(quote("  hi \t"), "true", "true"), (quote("  hi \t"), "true", "false"), (quote("  hi \t"), "false", "true")],
    "strip_escapes": text_cases(["a\nb\tc", "", "plain"]),
    "lstrip": [(quote("xxhixx"), quote("x")), (quote("xyhi"), quote("yx")), (quote("hi"), quote("z"))],
    "rstrip": [(quote("xxhixx"), quote("x")), (quote("hixy"), quote("yx")), (quote("hi"), quote("z"))],
    "path_join": [(quote("res://a"), quote("b.txt")), (quote("res://a/"), quote("/b")), (quote(""), quote("b"))],
    "unicode_at": [(quote("héllo"), "0"), (quote("héllo"), "1"), (quote("a✓"), "1")],
    "indent": [(quote("a\nb"), quote("\t")), (quote("a\n\nb"), quote("--")), (quote(""), quote(" "))],
    "dedent": text_cases(["\t\ta\n\t\tb", "  a\n    b", "flat"]),
    "xml_escape": [(quote(MARKUP[1]), "true"), (quote(MARKUP[1]), "false"), (quote("é"), "false")],
    "xml_unescape": text_cases(["a&lt;b&gt; &amp; &quot;q&quot;", "&#233;", "plain"]),
    "uri_encode": text_cases(["a b&c/é?", "plain", ""]),
    "uri_decode": text_cases(["a%20b%C3%A9+c", "plain", ""]),
    "uri_file_decode": text_cases(["a%20b%C3%A9+c", "plain", ""]),
    "c_unescape": text_cases(["a\\nb\\t\\\\", "\\\"q\\\"", "plain"]),
    "validate_node_name": text_cases(["a/b:c@d.e\"f%", "Node", ""]),
    "validate_filename": text_cases(["a/b:c?d*e", "file.txt", "x|y"]),
    "is_valid_filename": text_cases(["a/b", "file.txt", ""]),
    "is_valid_hex_number": [(quote("0xFF"), "true"), (quote("0xFF"), "false"), (quote("-ff"), "false"), (quote("xyz"), "false")],
    "is_valid_html_color": text_cases(["#ff0080", "ff0080", "#xyz", "red"]),
    "is_valid_ip_address": text_cases(["127.0.0.1", "::1", "300.1.1.1", ""]),
    "hex_to_int": text_cases(["0xff", "ff", "-0x1F", "0"]),
    "bin_to_int": text_cases(["0b101", "110", "-0b11", "0"]),
    "pad_decimals": [(quote("3.14159"), "2"), (quote("3"), "2"), (quote("3.14159"), "0")],
    "pad_zeros": [(quote("7"), "3"), (quote("-7.5"), "3"), (quote("1234"), "2")],
    "trim_prefix": [(quote("prefix_name"), quote("prefix_")), (quote("name"), quote("x")), (quote("éa"), quote("é"))],
    "trim_suffix": [(quote("name.txt"), quote(".txt")), (quote("name"), quote("x")), (quote("aé"), quote("é"))],
    "to_ascii_buffer": text_cases(["", "hello World", "~!"]),
    "to_multibyte_char_buffer": [(quote("hello"), quote("")), (quote("héllo"), quote("UTF-8")), (quote(""), quote(""))],
    "hex_decode": text_cases(["48656c6c6f", "00ff", ""]),
    "num": [("3.14159", "2"), ("-0.1", "-1"), ("12345678.0", "3")],
    "num_int64": [("255", "16", "true"), ("-255", "2", "false"), ("0", "10", "false")],
    "num_uint64": [("255", "16", "false"), ("-1", "10", "false"), ("35", "36", "true")],
    "num_scientific": [("0.0",), ("0.1",), ("-1.5e+30",)],
    "chr": [("65",), ("233",), ("128512",)],
    "humanize_size": [("0",), ("1023",), ("5000000",)],
}

DEFLATED = "PackedByteArray(120, 156, 203, 72, 205, 201, 201, 87, 200, 64, 144, 0, 58, 46, 6, 125)"
CHAIN = '[&"Object", &"RefCounted", &"Resource"]'
IS_PARENT = "@callable is_parent_class @ClassDB"
CONNECTED = f"@connected script_changed set_meta {OBJECT}"
OWN_METHOD = "@own set_meta"
SCALED_QUATERNIONS = [*UNIT_QUATERNIONS, "Quaternion(1, 2, -3, 4)"]

METHODS = {
    "Vector2.is_normalized": [("Vector2(1, 0)",), ("Vector2(0.6, 0.8)",), ("Vector2(3, -4)",)],
    "Vector2.is_equal_approx": [("Vector2(1, 2)", "Vector2(1, 2.0000002)"), ("Vector2(1, 2)", "Vector2(1, 2.1)")],
    "Vector2.is_finite": [("Vector2(1, 2)",), ("Vector2(1, inf)",), ("Vector2(nan, 0)",)],
    "Vector3.is_normalized": [("Vector3(1, 0, 0)",), ("Vector3(0, 0.6, 0.8)",), ("Vector3(1, -2, 3)",)],
    "Vector3.is_equal_approx": [("Vector3(1, 2, 3)", "Vector3(1, 2, 3.0000002)"), ("Vector3(1, 2, 3)", "Vector3(1, 2.1, 3)")],
    "Vector3.is_finite": [("Vector3(1, 2, 3)",), ("Vector3(1, inf, 0)",), ("Vector3(nan, 0, 0)",)],
    "Vector3.inverse": [("Vector3(1, -2, 4)",), ("Vector3(0.5, 2.25, -1.75)",)],
    "Vector3.octahedron_encode": [("Vector3(0, 1, 0)",), ("Vector3(0, 0.6, 0.8)",), ("Vector3(0.6, 0, -0.8)",)],
    "Vector3.octahedron_decode": [("Vector2(0.5, 0.5)",), ("Vector2(0.25, 0.75)",), ("Vector2(1, 0.5)",)],
    "Vector4.is_normalized": [("Vector4(1, 0, 0, 0)",), ("Vector4(0, 0.6, 0.8, 0)",), ("Vector4(1, -2, 3, 4)",)],
    "Vector4.is_equal_approx": [("Vector4(1, 2, 3, 4)", "Vector4(1, 2, 3, 4.0000002)"), ("Vector4(1, 2, 3, 4)", "Vector4(1, 2.1, 3, 4)")],
    "Vector4.is_finite": [("Vector4(1, 2, 3, 4)",), ("Vector4(1, inf, 0, 0)",), ("Vector4(nan, 0, 0, 0)",)],
    "Vector4.inverse": [("Vector4(1, -2, 4, 8)",), ("Vector4(0.5, 2.25, -1.75, 8)",)],
    "Vector2.clamp": [("Vector2(5, -5)", "Vector2(0, -1)", "Vector2(3, 3)"), ("Vector2(1, 2)", "Vector2(0, 0)", "Vector2(3, 3)")],
    "Vector2i.clamp": [("Vector2i(5, -5)", "Vector2i(0, -1)", "Vector2i(3, 3)"), ("Vector2i(1, 2)", "Vector2i(0, 0)", "Vector2i(3, 3)")],
    "Vector3.clamp": [("Vector3(5, -5, 1)", "Vector3(0, -1, 0)", "Vector3(3, 3, 3)"), ("Vector3(1, 2, 3)", "Vector3(0, 0, 0)", "Vector3(3, 3, 3)")],
    "Vector3i.clamp": [("Vector3i(5, -5, 1)", "Vector3i(0, -1, 0)", "Vector3i(3, 3, 3)"), ("Vector3i(1, 2, 3)", "Vector3i(0, 0, 0)", "Vector3i(3, 3, 3)")],
    "Vector4.clamp": [("Vector4(5, -5, 1, 9)", "Vector4(0, -1, 0, 0)", "Vector4(3, 3, 3, 3)"), ("Vector4(1, 2, 3, 0)", "Vector4(0, 0, 0, 0)", "Vector4(3, 3, 3, 3)")],
    "Vector4i.clamp": [("Vector4i(5, -5, 1, 9)", "Vector4i(0, -1, 0, 0)", "Vector4i(3, 3, 3, 3)"), ("Vector4i(1, 2, 3, 0)", "Vector4i(0, 0, 0, 0)", "Vector4i(3, 3, 3, 3)")],
    **{f"{vector}.clampf": [(TARGETS[vector][1], "-1.0", "2.0"), (TARGETS[vector][2], "0.0", "0.75")] for vector in ("Vector2", "Vector3", "Vector4")},
    **{f"{vector}.clampi": [(TARGETS[vector][1], "-1", "2"), (TARGETS[vector][2], "0", "10")] for vector in ("Vector2i", "Vector3i", "Vector4i")},
    "Rect2.intersects": [("Rect2(0, 0, 2, 2)", "Rect2(1, 1, 5, 5)", "false"), ("Rect2(0, 0, 2, 2)", "Rect2(2, 0, 2, 2)", "true"), ("Rect2(0, 0, 2, 2)", "Rect2(2, 0, 2, 2)", "false")],
    "Rect2.encloses": [("Rect2(0, 0, 9, 9)", "Rect2(1, 1, 5, 5)"), ("Rect2(0, 0, 2, 2)", "Rect2(1, 0, 2, 2)")],
    "Rect2i.encloses": [("Rect2i(0, 0, 9, 9)", "Rect2i(1, 1, 5, 5)"), ("Rect2i(0, 0, 2, 2)", "Rect2i(1, 0, 2, 2)")],
    "Rect2.has_point": [("Rect2(0, 0, 9, 9)", "Vector2(1, 1)"), ("Rect2(0, 0, 2, 2)", "Vector2(5, 0)")],
    "Rect2i.has_point": [("Rect2i(0, 0, 9, 9)", "Vector2i(1, 1)"), ("Rect2i(0, 0, 2, 2)", "Vector2i(5, 0)")],
    "Rect2.is_equal_approx": [("Rect2(1, 2, 3, 4)", "Rect2(1, 2, 3, 4)"), ("Rect2(1, 2, 3, 4)", "Rect2(1, 2, 3, 5)")],
    "Rect2.is_finite": [("Rect2(1, 2, 3, 4)",), ("Rect2(1, 2, inf, 4)",)],
    "Rect2.abs": [("Rect2(1, 2, -3, -4)",), ("Rect2(1, 2, 3, 4)",)],
    "Rect2i.abs": [("Rect2i(1, 2, -3, -4)",), ("Rect2i(1, 2, 3, 4)",)],
    "Transform2D.is_equal_approx": [(TARGETS["Transform2D"][1],) * 2, tuple(TARGETS["Transform2D"][:2])],
    "Transform2D.is_finite": [(TARGETS["Transform2D"][1],), ("Transform2D(1, 0, 0, 1, inf, 0)",)],
    "Plane.normalized": [("Plane(0, 1, 0, 5)",), ("Plane(1, 2, -2, 6)",)],
    "Plane.is_equal_approx": [(TARGETS["Plane"][1],) * 2, tuple(TARGETS["Plane"][:2])],
    "Plane.is_finite": [(TARGETS["Plane"][1],), ("Plane(0, 1, 0, inf)",)],
    "Plane.has_point": [("Plane(0, 1, 0, 2)", "Vector3(5, 2, 1)", "0.00001"), ("Plane(0, 1, 0, 2)", "Vector3(5, 3, 1)", "0.00001"), ("Plane(0, 1, 0, 2)", "Vector3(5, 3, 1)", "2.0")],
    "Plane.intersect_3": [("Plane(1, 0, 0, 1)", "Plane(0, 1, 0, 2)", "Plane(0, 0, 1, 3)"), ("Plane(1, 0, 0, 1)", "Plane(1, 0, 0, 2)", "Plane(0, 0, 1, 3)")],
    "Plane.intersects_ray": [("Plane(0, 1, 0, 2)", "Vector3(1, 5, 1)", "Vector3(0, -1, 0)"), ("Plane(0, 1, 0, 2)", "Vector3(1, 5, 1)", "Vector3(1, 0, 0)")],
    "Plane.intersects_segment": [("Plane(0, 1, 0, 2)", "Vector3(1, 5, 1)", "Vector3(1, 0, 3)"), ("Plane(0, 1, 0, 2)", "Vector3(1, 5, 1)", "Vector3(1, 4, 3)")],
    **{f"Quaternion.{name}": [(q,) for q in SCALED_QUATERNIONS] for name in ("length", "length_squared", "normalized", "is_normalized")},
    "Quaternion.is_equal_approx": [(UNIT_QUATERNIONS[1],) * 2, tuple(UNIT_QUATERNIONS[:2])],
    "Quaternion.is_finite": [(UNIT_QUATERNIONS[1],), ("Quaternion(0, inf, 0, 1)",)],
    "Quaternion.get_axis": [(q,) for q in UNIT_QUATERNIONS[1:]],
    **{
        f"AABB.get_shortest_axis{suffix}": [("AABB(0, 0, 0, 1, 2, 3)",), ("AABB(0, 0, 0, 3, 1, 2)",), ("AABB(0, 0, 0, 3, 2, 1)",)]
        for suffix in ("", "_index", "_size")
    },
    "AABB.abs": [("AABB(1, 2, 3, -4, 5, -6)",), ("AABB(1, 2, 3, 4, 5, 6)",)],
    "AABB.has_point": [("AABB(0, 0, 0, 9, 9, 9)", "Vector3(1, 2, 3)"), ("AABB(0, 0, 0, 1, 1, 1)", "Vector3(1, 2, 3)")],
    "AABB.encloses": [("AABB(0, 0, 0, 9, 9, 9)", "AABB(1, 1, 1, 2, 2, 2)"), ("AABB(0, 0, 0, 2, 2, 2)", "AABB(1, 1, 1, 2, 2, 2)")],
    "AABB.intersects": [("AABB(0, 0, 0, 2, 2, 2)", "AABB(1, 1, 1, 2, 2, 2)"), ("AABB(0, 0, 0, 1, 1, 1)", "AABB(5, 1, 1, 2, 2, 2)")],
    "AABB.intersects_plane": [("AABB(0, 0, 0, 2, 2, 2)", "Plane(0, 1, 0, 1)"), ("AABB(0, 0, 0, 2, 2, 2)", "Plane(0, 1, 0, 5)")],
    "AABB.is_equal_approx": [(TARGETS["AABB"][1],) * 2, tuple(TARGETS["AABB"][:2])],
    "AABB.is_finite": [(TARGETS["AABB"][1],), ("AABB(0, 0, 0, inf, 1, 1)",)],
    "AABB.intersects_segment": [("AABB(0, 0, 0, 2, 2, 2)", "Vector3(1, 5, 1)", "Vector3(1, -1, 1)"), ("AABB(0, 0, 0, 2, 2, 2)", "Vector3(5, 5, 5)", "Vector3(6, 6, 6)")],
    "AABB.intersects_ray": [("AABB(0, 0, 0, 2, 2, 2)", "Vector3(1, 5, 1)", "Vector3(0, -1, 0)"), ("AABB(0, 0, 0, 2, 2, 2)", "Vector3(5, 5, 5)", "Vector3(0, 1, 0)")],
    "Basis.slerp": [(ROTATIONS[0], ROTATIONS[1], "0.5"), (ROTATIONS[1], ROTATIONS[2], "0.25")],
    "Basis.is_equal_approx": [(ROTATIONS[1],) * 2, tuple(ROTATIONS[:2])],
    "Basis.is_finite": [(ROTATIONS[1],), ("Basis(1, 0, 0, 0, inf, 0, 0, 0, 1)",)],
    "Transform3D.is_equal_approx": [(TARGETS["Transform3D"][1],) * 2, tuple(TARGETS["Transform3D"][:2])],
    "Transform3D.is_finite": [(TARGETS["Transform3D"][1],), ("Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, inf, 0, 0)",)],
    "Projection.create_light_atlas_rect": [("Rect2(0, 0, 1, 1)",), ("Rect2(0.25, 0.5, 0.5, 0.25)",)],
    "Projection.create_perspective": [("70.0", "1.5", "0.1", "100.0", "false"), ("60.0", "0.5", "1.0", "50.0", "true")],
    "Projection.create_perspective_hmd": [("70.0", "1.5", "0.1", "100.0", "false", eye, "0.06", "1.0") for eye in ("1", "2")],
    "Projection.create_for_hmd": [(eye, "1.5", "0.06", "0.15", "0.04", "1.5", "0.1", "100.0") for eye in ("1", "2")],
    "Projection.create_orthogonal": [("-2.0", "2.0", "-1.0", "1.0", "0.1", "100.0"), ("0.0", "8.0", "0.0", "4.0", "-1.0", "1.0")],
    "Projection.create_orthogonal_aspect": [("5.0", "1.5", "0.1", "100.0", "false"), ("5.0", "0.5", "1.0", "50.0", "true")],
    "Projection.create_frustum": [("-2.0", "2.0", "-1.0", "1.0", "0.5", "100.0"), ("0.0", "8.0", "0.0", "4.0", "1.0", "10.0")],
    "Projection.create_frustum_aspect": [("5.0", "1.5", "Vector2(0, 0)", "0.1", "100.0", "false"), ("5.0", "0.5", "Vector2(0.5, 0.25)", "1.0", "50.0", "true")],
    "Projection.create_fit_aabb": [("AABB(1, 2, 3, 4, 5, 6.5)",), ("AABB(-1, -1.5, 0, 4, 5, 6)",)],
    "Projection.get_fovy": [("70.0", "1.5"), ("90.0", "0.5")],
    **{f"Projection.{name}": [(PERSPECTIVE,), (ORTHOGONAL,)] for name in ("get_z_far", "get_z_near", "get_aspect", "get_fov", "get_viewport_half_extents", "get_far_plane_half_extents", "get_lod_multiplier", "is_orthogonal")},
    "Projection.perspective_znear_adjusted": [(PERSPECTIVE, "0.5"), (PERSPECTIVE, "2.0")],
    "Projection.get_projection_plane": [(PERSPECTIVE, str(plane)) for plane in range(6)],
    "Projection.get_pixels_per_meter": [(PERSPECTIVE, "1920"), (ORTHOGONAL, "640")],
    "Color.clamp": [("Color(2, -1, 0.5, 1)", "Color(0, 0, 0, 0)", "Color(1, 1, 1, 1)"), ("Color(0.1, 0.9, 0.5, 1)", "Color(0.25, 0.25, 0.25, 0)", "Color(0.75, 0.75, 0.75, 0.5)")],
    "Color.is_equal_approx": [(TARGETS["Color"][1],) * 2, tuple(TARGETS["Color"][:2])],
    "Color.lightened": [(color, "0.25") for color in TARGETS["Color"]],
    "Color.darkened": [(color, "0.25") for color in TARGETS["Color"]],
    "Color.hex": [("4278190335",), ("305419896",), ("0",)],
    "Color.hex64": [("81985529216486895",), ("65535",), ("0",)],
    "Color.html": [(quote("#ff008040"),), (quote("0f8"),), (quote("1a2b3c"),)],
    "Color.html_is_valid": [(quote("#ff0080"),), (quote("#xyz"),), (quote(""),)],
    "Color.from_string": [(quote("red"), "Color(0, 0, 0, 1)"), (quote("#1a2b3c"), "Color(0, 0, 0, 1)"), (quote("nope"), "Color(0.25, 0.5, 0.75, 1)")],
    "Color.from_hsv": [("0.25", "0.5", "0.75", "1.0"), ("0.9", "1.0", "0.5", "0.25"), ("0.0", "0.0", "0.0", "0.0")],
    "Color.from_ok_hsl": [("0.25", "0.5", "0.75", "1.0"), ("0.9", "1.0", "0.5", "0.25"), ("0.0", "0.0", "0.0", "0.0")],
    "Color.from_rgbe9995": [("0",), ("2281734399",), ("4026531841",)],
    "Color.from_rgba8": [("255", "128", "0", "255"), ("1", "2", "3", "64"), ("0", "0", "0", "0")],
    **{f"NodePath.{name}": [(path,) for path in TARGETS["NodePath"][1:]] for name in ("get_concatenated_names", "get_concatenated_subnames")},
    "NodePath.get_name": [(TARGETS["NodePath"][1], "0"), (TARGETS["NodePath"][1], "1"), (TARGETS["NodePath"][2], "1")],
    "NodePath.get_subname": [(TARGETS["NodePath"][1], "0"), (TARGETS["NodePath"][1], "1")],
    "Callable.create": [("[1, 3]", '&"has"'), (OBJECT, '&"get_class"')],
    "Callable.callv": [("@callable has [1, 3]", "[3]"), ("@callable has [1, 3]", "[4]"), (f"@callable is_class {OBJECT}", '["Object"]')],
    "Callable.call": [("@callable has [1, 3]", "3"), ('@callable get {"a": 1}', '"a"', "5"), (f"@callable get_class {OBJECT}",)],
    "Callable.call_deferred": [("@callable has [1, 3]", "3")],
    "Callable.bind": [("@callable has [1, 3]", "3"), (f"@callable set_meta {OBJECT}", '"k"', "2.5")],
    "Callable.bindv": [("@callable has [1, 3]", "[3]"), (f"@callable set_meta {OBJECT}", '["k", 2.5]')],
    "Callable.unbind": [("@callable has [1, 3]", "1"), (f"@callable is_class {OBJECT}", "2")],
    **{
        f"Callable.{name}": [(target,) for target in (*TARGETS["Callable"][1:], "@bound has [1, 3]")]
        for name in ("get_bound_arguments", "get_bound_arguments_count", "get_unbound_arguments_count")
    },
    "Callable.hash": [("Callable()",), ("@callable has [1, 3]",)],
    "Callable.get_object_id": [("Callable()",), ("@callable has [1, 3]",)],
    "Signal.get_object_id": [("Signal()",)],
    "Signal.connect": [(TARGETS["Signal"][1], "@own get_class", "0"), (TARGETS["Signal"][1], "@own get_class", "4")],
    "Signal.disconnect": [(CONNECTED, OWN_METHOD)],
    "Signal.is_connected": [(CONNECTED, OWN_METHOD), (CONNECTED, "@own get_class")],
    "Signal.get_connections": [(CONNECTED,), (TARGETS["Signal"][1],)],
    "Signal.has_connections": [(CONNECTED,), (TARGETS["Signal"][1],)],
    "Signal.emit": [(CONNECTED, '"k"', "5"), (CONNECTED, '"other"', "[1, 2.5]")],
    "Dictionary.sort": [('{"b": 1, "a": 2, "c": 3}',), ("{3: 1, 1: 2, 2: 3}",), ("{}",)],
    "Dictionary.assign": [('{"a": 1}', '{"b": 2}'), ("{}", '{1: "x"}')],
    **{f"Dictionary.{name}": [('{"a": 1, "b": 2}', '{"a": 9, "c": 3}', "false"), ('{"a": 1, "b": 2}', '{"a": 9, "c": 3}', "true")] for name in ("merge", "merged")},
    "Dictionary.has": [('{"a": 1, 2: "b"}', '"a"'), ('{"a": 1, 2: "b"}', "2"), ('{"a": 1}', '"z"')],
    "Dictionary.has_all": [('{"a": 1, 2: "b"}', '["a", 2]'), ('{"a": 1}', '["a", "z"]')],
    "Dictionary.find_key": [('{"a": 1, 2: "b"}', '"b"'), ('{"a": 1}', "7")],
    "Dictionary.erase": [('{"a": 1, 2: "b"}', '"a"'), ('{"a": 1}', '"z"')],
    "Dictionary.get": [('{"a": 1}', '"a"', "null"), ('{"a": 1}', '"z"', "7"), ('{"a": 1}', '"z"', "null")],
    "Dictionary.get_or_add": [('{"a": 1}', '"a"', "null"), ('{"a": 1}', '"z"', "7")],
    "Dictionary.set": [('{"a": 1}', '"a"', "5"), ("{}", "2.5", '"v"')],
    "Dictionary.recursive_equal": [('{"a": [1]}', '{"a": [1]}', "0"), ('{"a": [1]}', '{"a": [2]}', "0")],
    **{
        f"Dictionary.{name}": [(TARGETS["Dictionary"][3], TARGETS["Dictionary"][3]), (TARGETS["Dictionary"][3], "{}"), ("{}", "{}")]
        for name in ("is_same_typed", "is_same_typed_key", "is_same_typed_value")
    },
    **{f"Array.{name}": [("[1]",), ("Array[int]([1])",), ("Array[RefCounted]([])",)] for name in ("get_typed_builtin", "get_typed_class_name")},
    **{
        f"Dictionary.{name}": [("{}",), (TARGETS["Dictionary"][3],), ("Dictionary[RefCounted, Node]({})",)]
        for name in ("get_typed_key_builtin", "get_typed_value_builtin", "get_typed_key_class_name", "get_typed_value_class_name")
    },
    "Array.assign": [("[1]", '["a", 2]'), ("Array[int]([1])", "[2, 3]")],
    "Array.append_array": [("[1]", '["a", 2]'), ("[]", "[null]")],
    "Array.set": [("[1, 2, 3]", "0", '"x"'), ("[1, 2, 3]", "2", "null")],
    "Array.fill": [("[1, 2, 3]", '"x"'), ("[]", "1")],
    "Array.erase": [("[1, 2, 1]", "1"), ("[1, 2]", "7")],
    "Array.resize": [("[1, 2, 3]", "1"), ("[1]", "3"), ("[1]", "0")],
    "Array.find": [('[1, "a", 1]', "1", "0"), ('[1, "a", 1]', "1", "1"), ("[1]", '"z"', "0")],
    "Array.rfind": [('[1, "a", 1]', "1", "-1"), ('[1, "a", 1]', "1", "1"), ("[1]", '"z"', "-1")],
    "Array.find_custom": [("[5, 3, 1]", "@callable has [1, 3]", "0"), ("[5, 3, 1]", "@callable has [1, 3]", "2"), ("[5]", "@callable has [1, 3]", "0")],
    "Array.rfind_custom": [("[5, 3, 1]", "@callable has [1, 3]", "-1"), ("[5, 3, 1]", "@callable has [1, 3]", "1"), ("[5]", "@callable has [1, 3]", "-1")],
    "Array.count": [('[1, "a", 1]', "1"), ("[1]", "2")],
    "Array.has": [('[1, "a", 1]', '"a"'), ("[1]", "2")],
    "Array.pop_at": [("[1, 2, 3]", "0"), ("[1, 2, 3]", "-1"), ("[1, 2, 3]", "1")],
    "Array.max": [("[3, 1, 2]",), ("[0.5, -2.25]",), ('["a", "b"]',)],
    "Array.min": [("[3, 1, 2]",), ("[0.5, -2.25]",), ('["a", "b"]',)],
    "Array.sort_custom": [(CHAIN, IS_PARENT), ('[&"Node", &"Node2D"]', IS_PARENT)],
    "Array.bsearch": [("[1, 3, 3, 5]", "3", "true"), ("[1, 3, 3, 5]", "3", "false"), ("[]", "3", "true")],
    "Array.bsearch_custom": [('[&"Resource", &"RefCounted", &"Object"]', '&"RefCounted"', IS_PARENT, "true"), ('[&"Resource", &"Object"]', '&"RefCounted"', IS_PARENT, "true")],
    "Array.slice": [("[1, 2, 3, 4]", "1", "3", "1", "false"), ("[1, 2, 3, 4]", "0", "2147483647", "2", "false"), ("[1, [2], 3]", "-1", "0", "-1", "true")],
    **{f"Array.{name}": [("[5, 3, 1]", "@callable has [1, 3]"), ("[3, 1]", "@callable has [1, 3]"), ("[5]", "@callable has [1, 3]")] for name in ("filter", "map", "any", "all")},
    "Array.reduce": [('["a", "b"]', '@callable get {"a": 1}', '"z"'), ('["b"]', '@callable get {"a": 1}', '"a"'), ("[]", '@callable get {"a": 1}', "7")],
    "Array.is_same_typed": [("Array[int]([1])", "Array[int]([])"), ("Array[int]([1])", "[1]"), ("[]", "[1]")],
    "PackedByteArray.compress": [(BYTES_48, "0"), (BYTES_48, "1"), (BYTES_48, "2"), (BYTES_48, "3")],
    "PackedByteArray.decompress": [(DEFLATED, "36", "1")],
    "PackedByteArray.decompress_dynamic": [(DEFLATED, "-1", "1"), (DEFLATED, "100", "1")],
    "PackedByteArray.get_string_from_ascii": [("PackedByteArray(104, 105)",), ("PackedByteArray()",)],
    "PackedByteArray.get_string_from_utf8": [("PackedByteArray(104, 195, 169)",), ("PackedByteArray()",)],
    "PackedByteArray.get_string_from_utf16": [("PackedByteArray(104, 0, 233, 0)",), ("PackedByteArray()",)],
    "PackedByteArray.get_string_from_utf32": [("PackedByteArray(104, 0, 0, 0, 233, 0, 0, 0)",), ("PackedByteArray()",)],
    "PackedByteArray.get_string_from_wchar": [("PackedByteArray(104, 0, 0, 0, 233, 0, 0, 0)",), ("PackedByteArray()",)],
    "PackedByteArray.get_string_from_multibyte_char": [("PackedByteArray(104, 105)", quote("")), ("PackedByteArray(104, 195, 169)", quote("UTF-8"))],
    **{f"PackedByteArray.{name}": [(ENCODED_INT, "0", "false"), (ENCODED_INT, "8", "false")] for name in ("decode_var", "decode_var_size")},
    "PackedByteArray.has_encoded_var": [(ENCODED_INT, "0", "false"), ("PackedByteArray(255, 0, 0, 0)", "0", "false")],
    "PackedByteArray.encode_var": [(BYTES_48, "0", "7", "false"), (BYTES_48, "8", '"abc"', "false"), (BYTES_48, "0", "Vector2(0.5, 2)", "false")],
    **{
        f"PackedByteArray.decode_{name}": [(BYTES_48, "0"), (BYTES_48, "1"), (BYTES_48, "40")]
        for name in ("u8", "s8", "u16", "s16", "u32", "s32", "u64", "s64", "half", "float", "double")
    },
    **{
        f"PackedByteArray.encode_{name}": [(BYTES_48, "0", "1"), (BYTES_48, "1", "-7"), (BYTES_48, "40", "100")]
        for name in ("u8", "s8", "u16", "s16", "u32", "s32", "u64", "s64")
    },
    **{
        f"PackedByteArray.encode_{name}": [(BYTES_48, "0", "0.5"), (BYTES_48, "1", "-2.25"), (BYTES_48, "40", "100.0")]
        for name in ("half", "float", "double")
    },
    **{f"PackedByteArray.bswap{bits}": [(BYTES_48, "0", "-1"), (BYTES_48, "8", "2")] for bits in ("16", "32", "64")},
    **{
        f"PackedByteArray.to_{name}_array": [("PackedByteArray()",), (BYTES_48,)]
        for name in ("int32", "int64", "float32", "float64", "vector2", "vector3", "vector4", "color")
    },
    "PackedByteArray.set": [("PackedByteArray(3, 1, 200)", "0", "255"), ("PackedByteArray(3, 1, 200)", "2", "0")],
}

CONSTRUCTORS = {
    "int.4": [(quote("12"),), (quote("-7"),), (quote("x"),)],
    "float.4": [(quote("12.5"),), (quote("-7"),), (quote("x"),)],
    "Quaternion.2": [(basis,) for basis in ROTATIONS],
    "Quaternion.3": [("Vector3(0, 1, 0)", "0.5"), ("Vector3(0.6, 0, 0.8)", "-2.25")],
    "Quaternion.4": [("Vector3(1, 0, 0)", "Vector3(0, 1, 0)"), ("Vector3(0, 0.6, 0.8)", "Vector3(1, 0, 0)")],
    "Quaternion.5": [("0.5", "0.5", "0.5", "0.5"), ("0.0", "0.6", "0.0", "0.8")],
    "Basis.3": [("Vector3(0, 1, 0)", "0.5"), ("Vector3(0.6, 0, 0.8)", "-2.25")],
    "Plane.5": [("Vector3(0, 0, 0)", "Vector3(1, 0, 0)", "Vector3(0, 0, 1)"), ("Vector3(1, 0, 0)", "Vector3(0, 1, 0)", "Vector3(0, 0, 1)")],
    "Color.5": [(quote("red"),), (quote("#1a2b3c"),), (quote("0f8"),)],
    "Color.6": [(quote("red"), "0.5"), (quote("#1a2b3c"), "0.0")],
    "StringName.2": [(text,) for text in TARGETS["String"]],
    "NodePath.2": [(quote("Main/Child:position:x"),), (quote("/root/Ünit"),), (quote(""),)],
    "Callable.2": [(OBJECT, '&"get_class"'), (OBJECT, '&"is_class"')],
    "Signal.2": [(OBJECT, '&"script_changed"'), (OBJECT, '&"property_list_changed"')],
    "Dictionary.2": [('{"a": 1}', "4", '&""', "null", "2", '&""', "null"), ("{1: 2.5}", "2", '&""', "null", "0", '&""', "null")],
    "Array.2": [("[1, 2]", "2", '&""', "null"), ("[]", "24", '&"Node"', "null"), ('["a"]', "4", '&""', "null")],
    "PackedByteArray.2": [("[1, 200, 3]",), ("[]",)],
    "PackedInt32Array.2": [("[1, -7, 3]",), ("[]",)],
    "PackedInt64Array.2": [("[1, -5000000000, 3]",), ("[]",)],
    "PackedFloat32Array.2": [("[0.5, -2.25, 3]",), ("[]",)],
    "PackedFloat64Array.2": [("[0.1, -2.25, 3]",), ("[]",)],
    "PackedStringArray.2": [('["a", "é", ""]',), ("[]",)],
    "PackedVector2Array.2": [("[Vector2(0.5, 1), Vector2(2, 3)]",), ("[]",)],
    "PackedVector3Array.2": [("[Vector3(0.5, 1, 2), Vector3(3, 4, 5)]",), ("[]",)],
    "PackedColorArray.2": [("[Color(0.25, 0.5, 0.75, 1), Color(1, 0, 0, 0.5)]",), ("[]",)],
    "PackedVector4Array.2": [("[Vector4(0.5, 1, 2, 3), Vector4(4, 5, 6, 7)]",), ("[]",)],
}

PACKED_ELEMENTS = {
    "PackedByteArray": "1",
    "PackedInt32Array": "1",
    "PackedInt64Array": "1",
    "PackedFloat32Array": "1.0",
    "PackedFloat64Array": "1.0",
    "PackedStringArray": '"o"',
    "PackedVector2Array": "Vector2(0, 0)",
    "PackedVector3Array": "Vector3(0, 0, 0)",
    "PackedColorArray": "Color(0, 0, 0, 1)",
    "PackedVector4Array": "Vector4(0, 0, 0, 0)",
}
PACKED_SEARCHES = {"has": [()], "count": [()], "erase": [()], "find": [("0",), ("2",)], "rfind": [("-1",), ("2",)]}

INDEX_COUNTS = {
    "Vector2": 2,
    "Vector2i": 2,
    "Vector3": 3,
    "Vector3i": 3,
    "Transform2D": 3,
    "Vector4": 4,
    "Vector4i": 4,
    "Quaternion": 4,
    "Basis": 3,
    "Projection": 4,
    "Color": 4,
}

CLASS_POOLS = {
    "bool": ["true", "false"],
    "int": ["1", "2", "0", "5", "-7"],
    "float": ["0.5", "2.0", "0.25", "0.0", "-2.25"],
    "String": quoted("a", "hello World", "b", ""),
    "StringName": ['&"a"', '&"b"', '&""'],
    "Variant": ["1", '"a"', "2.5", "true", "Vector2(0.5, 2.25)", "Color(0.25, 0.5, 0.75, 1)", '[1, "x"]', "null"],
    "NodePath": ['NodePath("Child")', 'NodePath("Child:position")', 'NodePath("..")', 'NodePath("")'],
    "Vector2": ["Vector2(3, 4)", "Vector2(0.5, 2.25)", "Vector2(1, 0)", "Vector2(0, 0)", "Vector2(3, -4)"],
    "Vector2i": ["Vector2i(1, 2)", "Vector2i(0, 0)", "Vector2i(16, 32)", "Vector2i(3, -4)"],
    "Vector3": ["Vector3(1, 2, 3)", "Vector3(0, 1, 0)", "Vector3(0.5, 2.25, -1.75)", "Vector3(0, 0, 0)"],
    "Vector3i": ["Vector3i(1, 2, 3)", "Vector3i(0, 0, 0)", "Vector3i(1, -2, 3)"],
    "Rect2": ["Rect2(1, 2, 3.5, 4)", "Rect2(0, 0, 1, 1)"],
    "Rect2i": ["Rect2i(1, 2, 3, 4)", "Rect2i(0, 0, 2, 2)"],
    "Callable": ["@callable has [1, 3]", "@callable is_empty [1, 3]", "Callable()"],
}
CLASS_NAMED = [
    ("int", r"layer_number", ["1", "2", "3"]),
    ("int", r"(.*_)?(width|height|size|count|amount|length|columns|rings|segments)", ["2", "4", "1", "16"]),
    ("int", r"(.*_)?(from|begin|start)(_.*)?", ["0", "1"]),
    ("int", r"(.*_)?(to|end)(_.*)?", ["1", "2"]),
    ("int", r"value", ["1", "2", "5", "0"]),
    ("int", r"(.*_)?(idx|index|id|column|line|caret|layer|surface|bone|joint|point|track|port|gutter|slot|frame|glyph|tab|char|position|pos|owner|key|terrain|terrain_set|x|y|level|mipmap|item|shape|stream|clip|input|output|menu|region|marker|section|section_idx|source|cluster|point_index)", ["0", "1", "2", "3"]),
    ("StringName", r"(.*_)?class(_name)?", ['&"Node2D"', '&"Object"', '&"Resource"']),
    ("StringName", r"(.*_)?action(_.*)?", ['&"ui_accept"', '&"ui_left"']),
    ("StringName", r"(.*_)?bus|send", ['&"Master"']),
    ("StringName", r"theme_type", ['&"a"', '&"b"']),
    ("StringName", r"(negative|positive)_(x|y)", ['&"ui_left"', '&"ui_right"']),
    ("String", r"theme_type", quoted("a", "b")),
    ("Vector2i", r"(atlas_)?coords(_.*)?|position", ["Vector2i(0, 0)", "Vector2i(1, 2)", "Vector2i(3, -4)"]),
    ("StringName", r"(.*_)?method", ['&"get_class"', '&"has_method"']),
    ("StringName", r"(.*_)?signal", ['&"script_changed"', '&"property_list_changed"']),
    ("StringName", r"(old_name|from|from_node|name|anim|animation|bone|bone_name)", ['&"a"', '&"b"']),
    ("StringName", r"(new_name|to|to_node|newname)", ['&"b"', '&"c"']),
    ("String", r"(.*_)?(locale|language)(_a)?", quoted("en", "fr", "de_DE")),
    ("String", r"(.*_)?locale_b", quoted("en_GB", "fr")),
    ("String", r"(.*_)?script", quoted("Latn", "Cyrl")),
    ("String", r"(char|string|text)", quoted("a", "one two", "b")),
    ("String", r"code|expression", quoted("1 + 2", "a")),
    ("String", r"path", quoted("a", "res://a", "/user/hand/left")),
    ("Vector2", r"(up_direction|up|normal|direction|axis)", ["Vector2(1, 0)", "Vector2(0, -1)", "Vector2(0.6, 0.8)"]),
    ("Vector3", r"(up_direction|up|normal|direction|axis|.*_axis)", ["Vector3(1, 0, 0)", "Vector3(0, 1, 0)", "Vector3(0, 0.6, 0.8)"]),
]
CLASS_FIXED = {
    ("Animation", "bezier_track_"): ("track_idx", "3"),
    ("Animation", "audio_track_"): ("track_idx", "4"),
    ("Animation", "animation_track_"): ("track_idx", "5"),
    ("Animation", "position_track_"): ("track_idx", "1"),
    ("Animation", "method_track_"): ("track_idx", "2"),
    ("Animation", "rotation_track_"): ("track_idx", "6"),
    ("Animation", "scale_track_"): ("track_idx", "7"),
    ("Animation", "blend_shape_track_"): ("track_idx", "8"),
}
CLASS_CHOICES = {
    "AnimationMixer": "AnimationPlayer",
    "AnimationNode": "AnimationNodeTransition",
    "AnimationRootNode": "AnimationNodeAnimation",
    "AudioEffect": "AudioEffectDelay",
    "AudioStream": "AudioStreamGenerator",
    "BaseButton": "Button",
    "CanvasItem": "Node2D",
    "CollisionObject2D": "StaticBody2D",
    "CollisionObject3D": "StaticBody3D",
    "Font": "FontVariation",
    "GeometryInstance3D": "MeshInstance3D",
    "InputEvent": "InputEventKey",
    "InputEventWithModifiers": "InputEventKey",
    "Joint2D": "PinJoint2D",
    "Joint3D": "PinJoint3D",
    "Light2D": "PointLight2D",
    "Light3D": "OmniLight3D",
    "Material": "StandardMaterial3D",
    "Mesh": "ArrayMesh",
    "PhysicsBody2D": "StaticBody2D",
    "PhysicsBody3D": "StaticBody3D",
    "PhysicsDirectBodyState2D": "PhysicsDirectBodyState2D",
    "PhysicsDirectBodyState3D": "PhysicsDirectBodyState3D",
    "PhysicsDirectSpaceState2D": "PhysicsDirectSpaceState2D",
    "PhysicsDirectSpaceState3D": "PhysicsDirectSpaceState3D",
    "Range": "HSlider",
    "Script": "GDScript",
    "Shape2D": "RectangleShape2D",
    "Shape3D": "BoxShape3D",
    "StreamPeer": "StreamPeerBuffer",
    "StyleBox": "StyleBoxFlat",
    "Texture": "PlaceholderTexture2D",
    "Texture2D": "ImageTexture",
    "Texture3D": "PlaceholderTexture3D",
    "TextureLayered": "PlaceholderTexture2DArray",
    "TextServer": "TextServer",
    "TileSetSource": "TileSetAtlasSource",
    "Viewport": "SubViewport",
    "VisualInstance3D": "MeshInstance3D",
}
SERVER_RIDS = {
    "PhysicsServer2D": {
        "": {"body": "body_create", "body_a": "body_create", "body_b": "body_create", "excepted_body": "body_create", "area": "area_create", "space": "space_create", "joint": "joint_create", "shape": "rectangle_shape_create", "rid": "body_create"},
        "joint_make_": {"body_a": "spaced_body", "body_b": "spaced_body"},
        "pin_joint_": {"joint": "pin_joint"},
        "damped_spring_joint_": {"joint": "damped_spring_joint"},
    },
    "PhysicsServer3D": {
        "": {"body": "body_create", "body_a": "body_create", "body_b": "body_create", "body_A": "body_create", "body_B": "body_create", "excepted_body": "body_create", "area": "area_create", "space": "space_create", "joint": "joint_create", "shape": "box_shape_create", "rid": "body_create"},
        "soft_body_": {"body": "soft_body_create"},
        "joint_make_": {"body_A": "spaced_body", "body_B": "spaced_body"},
        **{f"{kind}_joint_": {"joint": f"{kind}_joint"} for kind in ("pin", "hinge", "slider", "cone_twist", "generic_6dof")},
    },
    "NavigationServer2D": {"": {"map": "map_create", "region": "region_create", "link": "link_create", "agent": "agent_create", "obstacle": "obstacle_create", "parser": "source_geometry_parser_create", "rid": "map_create"}},
    "NavigationServer3D": {"": {"map": "map_create", "region": "region_create", "link": "link_create", "agent": "agent_create", "obstacle": "obstacle_create", "parser": "source_geometry_parser_create", "rid": "map_create"}},
    "TextServer": {"": {"font_rid": "create_font", "font": "create_font", "rid": "create_font", "shaped": "create_shaped_text"}},
    "RenderingServer": {
        "": {
            "viewport": "viewport_create", "item": "canvas_item_create", "light": "omni_light_create", "particles": "particles_create",
            "texture": "texture_2d_placeholder_create", "instance": "instance_create", "multimesh": "multimesh_create", "mesh": "mesh_create",
            "env": "environment_create", "environment": "environment_create", "probe": "reflection_probe_create", "voxel_gi": "voxel_gi_create",
            "material": "material_create", "particles_collision": "particles_collision_create", "decal": "decal_create", "lightmap": "lightmap_create",
            "occluder": "occluder_create", "camera": "camera_create", "scenario": "scenario_create", "skeleton": "skeleton_create", "shader": "shader_create",
            "canvas": "canvas_create", "sky": "sky_create", "base": "mesh_create", "canvas_texture": "canvas_texture_create", "fog_volume": "fog_volume_create",
            "compositor": "compositor_create", "effect": "compositor_effect_create", "camera_attributes": "camera_attributes_create",
            "notifier": "visibility_notifier_create", "parent": "canvas_item_create", "occluder_polygon": "canvas_occluder_polygon_create",
            "next_material": "material_create", "shadow_mesh": "mesh_create", "shader_material": "material_create", "proxy_to": "texture_2d_placeholder_create",
            "by_texture": "texture_2d_placeholder_create", "subemitter_particles": "particles_create", "rid": "canvas_item_create",
        },
        "canvas_light_": {"light": "canvas_light_create"},
        "canvas_light_occluder_": {"occluder": "canvas_light_occluder_create"},
        "canvas_set_item_": {"item": "canvas_item_create"},
        "canvas_item_attach_skeleton": {"skeleton": "skeleton_create"},
    },
}
