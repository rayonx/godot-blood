from pathlib import Path

import api as model
import classes as generated
import values

ROOT = Path(__file__).resolve().parent.parent
RUNNER = ROOT / "conformance" / "class_runner"
CASES = ROOT / "conformance" / "class_cases.tsv"
CALL_GROUP = 100
MAKE_GROUP = 200


def read_cases():
    lines = CASES.read_text(encoding="utf-8").removesuffix("\n").split("\n")
    return [line.split("\t") for line in lines[1:]]


def read_backs(row):
    return [tuple(part.split(" ")[0].split(".")) for part in row[8].split(";") if part not in ("result", "none")]


def into_variant(generator, type_name):
    plain = generator.plain_type(type_name)
    if "::" in plain:
        return ["godot.Variant.from(result.value)"]
    if plain in generator.classes and plain != "Object":
        convert = "godot.Variant.from(result.as_object())"
        return ["defer result.release()", convert] if generator.is_counted(plain) else [convert]
    return ["result"] if plain == "Variant" else ["godot.Variant.from(result)"]


def read_argument(generator, argument, place):
    plain, local = generator.plain_type(argument.type), f"argument{place}"
    source = f"read_input<{{}}>(inputs, {place})"
    if "::" in plain:
        return [f"let {local} = {generator.enum_type(plain)} {{ value: {source.format('i64')} }}"], local
    if plain in generated.TEXT and argument.default is not None:
        return [f"let {local} = {source.format('str')}"], local
    if plain in generator.classes:
        lines = [f"let {local} = {source.format('godot.Object')}"]
        if plain != "Object":
            lines = [f"let .Some({local}) = read_object<{generator.blood_type(plain)}>(inputs, {place}) else {{ return wrong_class() }}"]
            if generator.is_counted(plain):
                lines.append(f"defer {local}.release()")
        return lines, local
    lines = [f"let {local} = {source.format(generator.blood_type(plain))}"]
    if plain == "Variant" or plain not in values.NATIVE and generator.builtins[plain].has_destructor:
        lines.append(f"defer {local}.release()")
    return lines, local


def call_body(generator, owner, method):
    lines, passed = [], []
    blood = generator.blood_type(owner)
    if method.is_static:
        pass
    elif owner == "Object":
        lines.append("let target = read_input<godot.Object>(inputs, 0)")
    else:
        lines.append(f"let .Some(target) = read_input<godot.Object>(inputs, 0).cast<{blood}>() else {{ return wrong_class() }}")
        if generator.is_counted(owner):
            lines.append("defer target.release()")
    for place, argument in enumerate(method.arguments, 1):
        setup, local = read_argument(generator, argument, place)
        lines += setup
        is_optional = generator.parameter(argument, "A").shown.endswith("= .None")
        passed.append(f".Some({local})" if is_optional else local)
    if method.is_vararg:
        passed.append("[]")
    receiver = blood if method.is_static else "target"
    call = f"{receiver}.{generated.safe(generator.method_name(owner, method.name))}({', '.join(passed)})"
    if method.return_type:
        lines += [f"let result = {call}", *into_variant(generator, method.return_type)]
    else:
        lines += [call, "godot.Variant.from(godot.Nil {})"]
    return lines


def make_body(generator, class_name):
    is_singleton = class_name in generator.api.singletons
    lines = [f"let made = {generator.blood_type(class_name)}.{'singleton' if is_singleton else 'new'}()"] if class_name != "Object" else ["let made = godot.Object.new()"]
    if generator.is_counted(class_name):
        lines.append("defer made.release()")
    lines.append("godot.Variant.from(made)" if class_name == "Object" else "godot.Variant.from(made.as_object())")
    return lines


def dispatch(name, parameters, passed, arms):
    lines = [f"    match {passed} {{", *(f"        {number} => {call}" for number, call in arms), "        _ => godot.Variant.from(godot.Nil {})", "    }"]
    return "\n".join([f"priv fn {name}({parameters}) -> godot.Variant needs {{ godot.Engine }} {{", *lines, "}"])


def grouped_bodies(prefix, parameters, inputs, bodies, size):
    parts, groups = [], []
    for start in range(0, len(bodies), size):
        group = f"{prefix}_group{start // size}"
        lines = ["    match index {"]
        for number in range(start, min(start + size, len(bodies))):
            lines.append(f"        {number} => {{")
            lines += [f"            {line}" for line in bodies[number]]
            lines.append("        }")
        lines += ["        _ => godot.Variant.from(godot.Nil {})", "    }"]
        signature = ", ".join(filter(None, ["index: i64", parameters]))
        parts.append("\n".join([f"priv fn {group}({signature}) -> godot.Variant needs {{ godot.Engine }} {{", *lines, "}"]))
        passed = ", ".join(filter(None, ["index", inputs]))
        groups.append((start // size, f"{group}({passed})"))
    parts.append(dispatch(f"{prefix}_number", ", ".join(filter(None, ["index: i64", parameters])), f"index / {size}", groups))
    return parts


def main():
    generator = generated.Generator(model.load())
    calls = list(dict.fromkeys(call for row in read_cases() for call in [(row[2], row[3]), *read_backs(row)]))
    makes = [c.name for c in generator.api.classes if c.is_instantiable or c.name in generator.api.singletons]
    methods = {(c.name, m.name): m for c in generator.api.classes for m in c.methods}
    parts = ["namespace class_runner"]
    call_bodies = [call_body(generator, owner, methods[owner, name]) for owner, name in calls]
    make_bodies = [make_body(generator, name) for name in makes]
    parts += grouped_bodies("call", "inputs: godot.Array", "inputs", call_bodies, CALL_GROUP)
    parts += grouped_bodies("make", "", "", make_bodies, MAKE_GROUP)
    rows = ["kind\tname\tindex\tway"]
    rows += [f"call\t{owner}.{name}\t{i}\tmethod" for i, (owner, name) in enumerate(calls)]
    rows += [f"make\t{name}\t{i}\t{'singleton' if name in generator.api.singletons else 'new'}" for i, (name,) in enumerate((m,) for m in makes)]
    outputs = {"calls.blood": "\n\n".join(parts) + "\n", "project/calls.tsv": "\n".join(rows) + "\n"}
    for name, text in outputs.items():
        generated.write(RUNNER / name, text)
        print(f"conformance/class_runner/{name}: {len(text):,} bytes")


if __name__ == "__main__":
    main()
