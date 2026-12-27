import sys
from pathlib import Path

import api as model
import samples

OUTPUT = Path(__file__).resolve().parent.parent / "conformance"

CASE_COLUMNS = ["id", "kind", "type", "name", "index", "hash", "return_type", "argument_types", "observe", "target", "arguments"]
RESOLVE_COLUMNS = ["id", "group", "type", "name", "index", "hash", "right_type"]

SIDE_EFFECT = "writes to the console and returns nothing"
EXCLUDED = {
    **{
        f"u.{name}": SIDE_EFFECT
        for name in ("print", "print_rich", "printerr", "printt", "prints", "printraw", "print_verbose", "push_error", "push_warning")
    },
    "u.randomize": "seeds the generator from the clock and returns nothing",
    "u.rid_allocate_id": "returns a process-wide counter that depends on earlier engine activity",
    "m.Callable.call_deferred": "runs after the current frame and returns nothing",
    **{
        f"o.StringName.{name}.StringName": "orders by memory address, so the answer changes between runs"
        for name in ("less", "less_equal", "greater", "greater_equal")
    },
}
NO_ORACLE = {
    "rpc": "needs a node in a multiplayer session and errors by design without one",
    "nil": "GDScript has no syntax for constructing Nil",
    "xor": "GDScript has no xor operator",
    "format_object": "the text contains an instance id that changes between runs",
}

SPECIAL_OBSERVE = {
    "u.seed": "random",
    "u.weakref": "reference",
    "m.Signal.emit": "object",
    "m.Array.make_read_only": "read_only",
    "m.Dictionary.make_read_only": "read_only",
    "m.Dictionary.sort": "keys",
}
EQUALITY = {"==", "!=", "<", "<=", ">", ">="}


def escape(text):
    return text.replace("\\", "\\\\").replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")


def write_table(path, columns, rows):
    lines = ["\t".join(columns)]
    lines += ["\t".join(escape(str(cell)) for cell in row) for row in rows]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def argument_pool(argument):
    named = samples.NAMED_ARGUMENTS.get((argument.type, argument.name))
    return named or samples.ARGUMENTS[argument.type]


def rotate(pool, start):
    return pool[start % len(pool)]


def argument_sets(arguments, count, start=0):
    pools = [argument_pool(a) for a in arguments]
    return [tuple(rotate(pool, case + place + start) for place, pool in enumerate(pools)) for case in range(count)]


def default_count(arguments):
    return max((min(len(argument_pool(a)), 4) for a in arguments), default=1)


def utility_sets(function):
    if function.name in samples.UTILITY_ARGUMENTS:
        return samples.UTILITY_ARGUMENTS[function.name]
    return argument_sets(function.arguments, default_count(function.arguments))


def method_sets(builtin, method):
    key = f"{builtin.name}.{method.name}"
    if key in samples.METHODS:
        return samples.METHODS[key]
    if builtin.name in ("String", "StringName") and method.name in samples.STRING_METHODS:
        prefix = "&" if builtin.name == "StringName" else ""
        rows = samples.STRING_METHODS[method.name]
        return rows if method.is_static else [(prefix + row[0], *row[1:]) for row in rows]
    if builtin.name in samples.PACKED_ELEMENTS and method.name in samples.PACKED_SEARCHES:
        element = samples.PACKED_ELEMENTS[builtin.name]
        return [
            (target, element, *rest)
            for target in samples.TARGETS[builtin.name][1:3]
            for rest in samples.PACKED_SEARCHES[method.name]
        ]
    if method.is_static:
        return argument_sets(method.arguments, default_count(method.arguments))
    targets = samples.TARGETS[builtin.name]
    names = {a.name for a in method.arguments}
    if method.name in samples.NEEDS_ELEMENTS or names & samples.NEEDS_ELEMENTS_ARGUMENTS:
        targets = targets[1:3]
    count = min(max(len(targets), default_count(method.arguments)), 4)
    start = 1 if method.arguments and method.arguments[0].type == builtin.name != "String" else 0
    arguments = argument_sets(method.arguments, count, start)
    return [(rotate(targets, case), *arguments[case]) for case in range(count)]


def constructor_sets(builtin, constructor):
    key = f"{builtin.name}.{constructor.index}"
    if key in samples.CONSTRUCTORS:
        return samples.CONSTRUCTORS[key]
    return argument_sets(constructor.arguments, default_count(constructor.arguments))


def container_of(kind, element):
    if kind == "Array":
        return f"[{element}]"
    return f"{{{element}: 1}}"


def membership_sets(left_type, right_type):
    left = [t for t in samples.ARGUMENTS[left_type] if not t.startswith("@")]
    if right_type in ("Array", "Dictionary"):
        sets = [(value, container_of(right_type, value)) for value in left]
        return sets + [(left[-1], container_of(right_type, '"other"'))]
    if right_type == "Object":
        prefix = "&" if left_type == "StringName" else ""
        return [(prefix + samples.quote(name), samples.OBJECT) for name in ("script", "missing")]
    right = samples.TARGETS[right_type]
    return [(value, rotate(right, case + 1)) for case, value in enumerate(left)]


def format_sets(left_type, right_type):
    prefix = "&" if left_type == "StringName" else ""
    if right_type == "Array":
        rows = [("%s-%s", '[1, "b"]'), ("%05d|%.2f", "[42, 2.5]")]
    else:
        formats = {"int": ["%d", "%x", "%05d"], "float": ["%.3f", "%s", "%8.2f"]}.get(right_type, ["<%s>"])
        values = ["null"] if right_type == "Variant" else samples.TARGETS[right_type]
        rows = [(rotate(formats, case), value) for case, value in enumerate(values)]
    return [(prefix + samples.quote(text), value) for text, value in rows]


def operator_sets(builtin, operator):
    left = samples.TARGETS[builtin.name]
    right_type = operator.right_type
    if right_type is None:
        zero = ["Plane(0, 0, 0, 0)"] if (builtin.name, operator.symbol) == ("Plane", "not") else []
        return [(value,) for value in left + zero]
    if right_type == "Variant":
        return [(value, "null") for value in left] if operator.symbol != "%" else format_sets(builtin.name, right_type)
    if operator.symbol == "in":
        return membership_sets(builtin.name, right_type)
    if operator.symbol == "%" and builtin.name in ("String", "StringName"):
        return format_sets(builtin.name, right_type)
    right = samples.TARGETS[right_type]
    if operator.symbol in ("and", "or"):
        return [(a, b) for a in left for b in right]
    if operator.symbol in ("/", "%"):
        right = {
            "int": ["2", "-7", "3"],
            "float": ["0.5", "-2.25", "3.0"],
            "Vector2": ["Vector2(3, -4)", "Vector2(0.5, 2.25)"],
            "Vector2i": ["Vector2i(3, -4)", "Vector2i(-7, 12)"],
            "Vector3": ["Vector3(1, -2, 3)", "Vector3(0.5, 2.25, -1.75)"],
            "Vector3i": ["Vector3i(1, -2, 3)", "Vector3i(-7, 12, 5)"],
            "Vector4": ["Vector4(1, -2, 3, 4)", "Vector4(0.5, 2.25, -1.75, 8)"],
            "Vector4i": ["Vector4i(1, -2, 3, 4)", "Vector4i(-7, 12, 5, 9)"],
            "Color": ["Color(0.25, 0.5, 0.75, 1)", "Color(1, 0.2, 0.1, 0.5)"],
        }[right_type]
    if operator.symbol == "**":
        left = ["2", "3", "-7"] if builtin.name == "int" else ["0.5", "2.25", "3.0"]
        right = ["0", "5", "2"] if right_type == "int" else ["0.5", "-2.25", "2.0"]
        left = left[:2] + ["4"] if (builtin.name, right_type) == ("int", "float") else left
    if operator.symbol in ("<<", ">>"):
        left, right = ["1", "255", "1024"], ["0", "1", "5"]
    if operator.symbol in ("&", "|", "^"):
        left, right = ["12", "-7", "0"], ["10", "255", "5"]
    offset = 1 if builtin.name == right_type and operator.symbol not in ("/", "%") else 0
    sets = [(value, rotate(right, case + offset)) for case, value in enumerate(left)]
    if operator.symbol in EQUALITY and builtin.name == right_type:
        sets.append((left[-1], left[-1]))
    return sets


def index_sets(builtin):
    if builtin.is_keyed:
        return [("Variant", '{"a": 1, 2: "b"}', key) for key in ('"a"', "2")]
    target = samples.TARGETS[builtin.name][2 if builtin.name == "Quaternion" else 1]
    return [("int", target, str(index)) for index in range(samples.INDEX_COUNTS.get(builtin.name, 3))]


def observed(key, function):
    if key in EXCLUDED:
        return "none"
    if key in SPECIAL_OBSERVE:
        return SPECIAL_OBSERVE[key]
    changes_target = key.startswith("m.") and not function.is_const and not function.is_static
    if function.return_type is None:
        return "target"
    return "both" if changes_target else "result"


def signature(arguments, given):
    types = [a.type for a in arguments]
    return ",".join(types + ["Variant"] * (len(given) - len(types)))


def required_counts(api):
    functions = {f"u.{u.name}": u for u in api.utilities}
    functions |= {f"c.{b.name}.{c.index}": c for b in api.builtins for c in b.constructors}
    functions |= {f"m.{b.name}.{m.name}": m for b in api.builtins for m in b.methods}
    counts = {key: sum(a.default is None for a in function.arguments) for key, function in functions.items()}
    return {key: count for key, count in counts.items() if count < len(functions[key].arguments)}


def without_defaults(arguments, sets):
    optional = sum(a.default is not None for a in arguments)
    if not optional:
        return []
    return list(dict.fromkeys(tuple(given[:-optional]) for given in sets))


def build_cases(api, skipped):
    rows = []

    def add(key, kind, type_name, name, index, hash_value, return_type, types, observe, target, sets, declared=()):
        numbered = [(str(case), given) for case, given in enumerate(sets)]
        numbered += [(f"default{case}", given) for case, given in enumerate(without_defaults(declared, sets))]
        for case, given in numbered:
            place = given[0] if target else ""
            arguments = given[1:] if target else given
            argument_types = types(arguments) if callable(types) else types
            rows.append([f"{key}.{case}", kind, type_name, name, index, hash_value, return_type or "void", argument_types, observe, place, *arguments])

    for u in api.utilities:
        key = f"u.{u.name}"
        add(key, "utility", "", u.name, "", u.hash, u.return_type, lambda g, u=u: signature(u.arguments, g), observed(key, u), False, utility_sets(u), u.arguments)
    for b in api.builtins:
        for c in b.constructors:
            key = f"c.{b.name}.{c.index}"
            if key not in skipped:
                add(key, "constructor", b.name, b.name, c.index, "", b.name, signature(c.arguments, ()), "result", False, constructor_sets(b, c), c.arguments)
        for m in b.methods:
            key = f"m.{b.name}.{m.name}"
            if key in skipped:
                continue
            kind = "static" if m.is_static else "method"
            types = lambda g, m=m: signature(m.arguments, g)
            add(key, kind, b.name, m.name, "", m.hash, m.return_type, types, observed(key, m), not m.is_static, method_sets(b, m), m.arguments)
        for o in b.operators:
            key = operator_key(b, o)
            if key not in skipped:
                add(key, "operator", b.name, o.symbol, o.code, "", o.return_type, o.right_type or "", "none" if key in EXCLUDED else "result", True, operator_sets(b, o))
        for m in b.members:
            add(f"p.{b.name}.{m.name}", "member", b.name, m.name, "", "", m.type, "", "result", True, [(t,) for t in samples.TARGETS[b.name]])
        for c in b.constants:
            add(f"k.{b.name}.{c.name}", "constant", b.name, c.name, "", "", c.type, "", "result", False, [()])
        for enum in b.enums:
            for name in enum.values:
                add(f"v.{b.name}.{name}", "enum", b.name, name, "", "", "int", "", "result", False, [()])
        if b.index_type:
            sets = index_sets(b)
            kind = "key" if b.is_keyed else "index"
            add(f"i.{b.name}", kind, b.name, "[]", "", "", b.index_type, sets[0][0], "result", True, [s[1:] for s in sets])
    return rows


def operator_key(builtin, operator):
    right = f".{operator.right_type}" if operator.right_type else ""
    return f"o.{builtin.name}.{operator.name}{right}"


def unreachable(api):
    reasons = {f"m.Callable.{name}": NO_ORACLE["rpc"] for name in ("rpc", "rpc_id")}
    for b in api.builtins:
        if b.name == "Nil":
            reasons.update({f"c.Nil.{c.index}": NO_ORACLE["nil"] for c in b.constructors})
        for o in b.operators:
            if o.symbol == "xor":
                reasons[operator_key(b, o)] = NO_ORACLE["xor"]
            if o.symbol == "%" and o.right_type == "Object":
                reasons[operator_key(b, o)] = NO_ORACLE["format_object"]
    return reasons


def build_resolve(api):
    rows = [[f"u.{u.name}", "utility", "", u.name, "", u.hash, ""] for u in api.utilities]
    for b in api.builtins:
        rows += [[f"m.{b.name}.{m.name}", "method", b.name, m.name, "", m.hash, ""] for m in b.methods]
    for b in api.builtins:
        rows += [[f"c.{b.name}.{c.index}", "constructor", b.name, "", c.index, "", ""] for c in b.constructors]
    rows += [[f"x.{b.name}", "destructor", b.name, "", "", "", ""] for b in api.builtins if b.has_destructor]
    for b in api.builtins:
        for o in b.operators:
            right = "Nil" if o.right_type in (None, "Variant") else o.right_type
            rows.append([operator_key(b, o), "operator", b.name, o.symbol, o.code, "", right])
    for c in api.classes:
        rows += [[f"e.{c.name}.{m.name}", "class_method", c.name, m.name, "", m.hash, ""] for m in c.methods if not m.is_virtual]
    return rows


def main():
    api = model.load()
    skipped = unreachable(api)
    cases = build_cases(api, skipped)
    resolve = build_resolve(api)
    exclusions = {**EXCLUDED, **skipped}
    for name, rows in (("cases", cases), ("resolve", resolve)):
        if len({row[0] for row in rows}) != len(rows):
            sys.exit(f"duplicate ids in {name}")
    unknown = set(exclusions) - {row[0] for row in resolve}
    if unknown:
        sys.exit(f"exclusions name unknown functions: {sorted(unknown)}")
    missing = {row[0] for row in resolve if row[1] not in ("class_method", "destructor")} - {row[0].rpartition(".")[0] for row in cases} - set(exclusions)
    if missing:
        sys.exit(f"functions without a case or an exclusion: {sorted(missing)}")
    with_defaults = set(required_counts(api))
    left_out = {row[0].rpartition(".")[0] for row in cases if ".default" in row[0]}
    if with_defaults != left_out:
        sys.exit(f"functions whose defaults are never left out: {sorted(with_defaults - left_out)}")
    write_table(OUTPUT / "cases.tsv", CASE_COLUMNS, cases)
    write_table(OUTPUT / "resolve.tsv", RESOLVE_COLUMNS, resolve)
    write_table(OUTPUT / "exclusions.tsv", ["id", "reason"], sorted(exclusions.items()))
    virtual = sum(m.is_virtual for c in api.classes for m in c.methods)
    print(f"cases: {len(cases)}")
    print(f"functions with defaults: {len(with_defaults)}")
    print(f"excluded functions: {len(exclusions)}")
    for group in dict.fromkeys(row[1] for row in resolve):
        print(f"resolve {group}: {sum(row[1] == group for row in resolve)}")
    print(f"virtual methods left out of resolve: {virtual}")


if __name__ == "__main__":
    main()
