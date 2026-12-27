import re
import sys
from pathlib import Path

import api as model
import builtin as bindings
import cases
import samples
import values

ROOT = Path(__file__).resolve().parent.parent
RUNNER = ROOT / "conformance" / "runner"
CHUNK = 100
WIDEN = {"f32": ("f64", ".to_f64()"), "i32": ("i64", ".to_i64()")}


def echo(name, blood, is_owning):
    needs = " needs { godot.Engine }" if is_owning else ""
    body = "value.retain()" if is_owning else "value"
    return f"fn BloodRunner.echo_{name}(mut runner: BloodRunner, value: {blood}) -> {blood}{needs} {{ {body} }}"


def convert(name, blood):
    return (
        f"fn BloodRunner.convert_{name}(mut runner: BloodRunner, value: godot.Variant) -> godot.Variant needs {{ godot.Engine }} {{\n"
        f"    godot.Variant.from(value.to<{blood}>())\n}}"
    )


def member(name, blood, field, stored):
    returned, widen = WIDEN.get(stored, (f"godot.{stored}", ""))
    return f"fn BloodRunner.member_{name}_{field}(mut runner: BloodRunner, value: {blood}) -> {returned} {{ value.{field}{widen} }}"


def blood_type(name):
    name = values.blood_name(name)
    return name if name in ("bool", "i64", "f64") else f"godot.{name}"


def qualified(builtin):
    return blood_type(builtin.name)


def stored_members(builtin):
    return [(f, m.name, values.STORAGE.get(m.storage, m.storage)) for f, m in values.fields(builtin)]


def runner_blood(api):
    functions, names = [], []
    for builtin in api.builtins:
        name, blood = builtin.name.lower(), qualified(builtin)
        functions += [echo(name, blood, builtin.has_destructor), convert(name, blood)]
        names += [f"echo_{name}", f"convert_{name}"]
        for field, _, stored in stored_members(builtin):
            functions.append(member(name, blood, field, stored))
            names.append(f"member_{name}_{field}")
    functions.append(echo("variant", "godot.Variant", True))
    names.append("echo_variant")
    methods = [f'    class.method1("{n}", "value", BloodRunner.{n})' for n in names]
    describe = "\n".join(["priv fn describe_values(mut class: godot.Class<BloodRunner>) needs { godot.Engine } {", *methods, "}"])
    return "\n\n".join(["namespace runner", *functions, describe]) + "\n"


def typed_calls(api):
    lines = ["extends RefCounted", "", "", "static func call_typed(runner: BloodRunner, type: String, value: Variant) -> Variant:", "\tmatch type:"]
    for builtin in api.builtins:
        name = builtin.name
        annotation = "Variant" if name == "Nil" else name
        lines += [f'\t\t"{name}":', f"\t\t\tvar typed: {annotation} = value", f"\t\t\treturn runner.echo_{name.lower()}(typed)"]
    lines += ['\t\t"Variant":', "\t\t\treturn runner.echo_variant(value)", "\treturn null", ""]
    return "\n".join(lines)


def sample_rows(api):
    rows = ["type\tmembers\tsample"]
    everything = {b.name: ",".join(f"{field}:{name}" for field, name, _ in stored_members(b)) for b in api.builtins}
    for name, members in everything.items():
        rows += [f"{name}\t{members}\t{sample}" for sample in samples.TARGETS[name]]
    rows += [f"Variant\t\t{sample}" for name in samples.TARGETS for sample in samples.TARGETS[name]]
    return "\n".join(rows) + "\n"


class CaseWriter:
    def __init__(self, api):
        self.generator = bindings.Generator(api)
        self.generator.files()
        self.entries = self.generator.entries
        self.required = cases.required_counts(api)
        self.owning = {b.name for b in api.builtins if b.has_destructor} | {"Variant"}

    def take(self, local, type_name, place, is_mutable=False):
        read = f"given.get_index({place})"
        if type_name == "Object":
            return [f"let {local} = godot.instance_from_id({read}.into<i64>())"]
        blood = blood_type(type_name)
        lines = [f"let {local} = {read}" + ("" if type_name == "Variant" else f".into<{blood}>()")]
        if type_name in self.owning:
            lines.append(f"defer {blood}.release(move {local})")
        return lines

    def body(self, key, count):
        entry = self.entries[key]
        if key.startswith("k."):
            return [f"godot.Variant.from(godot.{entry.name})"]
        if key.startswith("v."):
            return [f"godot.Variant.from(godot.{entry.name}.value)"]
        is_shortened = count == self.required.get(key)
        if is_shortened:
            entry = self.entries.get(f"{key}.default", entry)
        rest = f"{key}.with"
        types = entry.parameters[:count] if is_shortened else entry.parameters
        if rest in self.entries and count != len(types):
            entry = self.entries[rest]
            types = entry.parameters + ["Variant"] * (count - len(entry.parameters))
        if count != len(types):
            sys.exit(f"{key}: a case gives {count} arguments, the function takes {len(types)}")
        lines = []
        target_type = key.split(".")[1] if entry.receiver else None
        if target_type:
            lines += self.take("target", target_type, 0)
        names = [f"a{i}" for i in range(count)]
        for place, (name, type_name) in enumerate(zip(names, types), 1):
            lines += self.take(name, type_name, place)
        given = names
        if entry.is_variadic:
            fixed = len(entry.parameters)
            listed = ", ".join(f"godot.arg({name})" for name in names[fixed:])
            given = [*names[:fixed], f"[{listed}]"]
        if entry.receiver:
            given = [("mut " if entry.is_mutating else "") + "target", *given]
        owner, _, short = entry.name.rpartition(".")
        name = f"{owner}.{bindings.safe(short)}" if owner else bindings.safe(short)
        call = f"godot.{name}({', '.join(given)})"
        if entry.returned:
            lines.append(f"let result = {call}")
        else:
            lines += [call, "let result = godot.Nil {}"]
        if entry.is_mutating:
            lines.append("given.set_index(0, target)")
        lines.append("godot.Variant.from(move result)" if entry.returned in self.owning else "godot.Variant.from(result)")
        return lines

    def function(self, key, counts):
        name = "call_" + re.sub(r"\W", "_", key).lower()
        head = f"priv fn {name}(mut given: godot.Array) -> godot.Variant needs {{ godot.Engine }} {{"
        lines = []
        *branches, last = sorted(counts)
        for count in branches:
            lines.append(f"    if given.size() == {count + 1} {{")
            inner = self.body(key, count)
            lines += [f"        {line}" for line in inner[:-1]]
            lines += [f"        return {inner[-1]}", "    }"]
        lines += [f"    {line}" for line in self.body(key, last)]
        return name, "\n".join([head, *lines, "}"])


def write_samples(api):
    rows = []
    for b in api.builtins:
        targets = samples.TARGETS[b.name]
        for m in b.members:
            pool = samples.ARGUMENTS[m.type]
            for place, target in enumerate(targets):
                rows.append([f"p.{b.name}.{m.name}.set", f"t.{m.name} = a[0]", target, cases.rotate(pool, place + 1)])
        if not b.index_type:
            continue
        pool = samples.ARGUMENTS[b.index_type]
        for place, given in enumerate(cases.index_sets(b)):
            rows.append([f"i.{b.name}.set", "t[a[0]] = a[1]", given[1], given[2], cases.rotate(pool, place + 1)])
        if b.is_keyed:
            rows.append([f"i.{b.name}.set", "t[a[0]] = a[1]", "{}", '&"new"', "[1, 2]"])
    return rows


def case_files(api):
    writer = CaseWriter(api)
    writes = write_samples(api)
    counts = {}
    for row in cases.build_cases(api, cases.unreachable(api)):
        counts.setdefault(row[0].rpartition(".")[0], set()).add(len(row) - 10)
    for row in writes:
        counts.setdefault(row[0], set()).add(len(row) - 3)
    missing = set(writer.entries) - set(counts) - set(cases.unreachable(api))
    missing = {key for key in missing if not key.endswith((".with", ".default"))}
    if missing:
        sys.exit(f"functions without a case: {sorted(missing)}")
    groups, names = {}, []
    for key, given in counts.items():
        name, text = writer.function(key, given)
        groups.setdefault(key[0], []).append(text)
        names.append(name)
    if len(set(names)) != len(names):
        sys.exit("two case functions share a name")
    chunks = [names[start : start + CHUNK] for start in range(0, len(names), CHUNK)]
    dispatch = []
    for number, chunk in enumerate(chunks):
        arms = [f"        {place} => {name}(mut given)" for place, name in enumerate(chunk)]
        head = f"priv fn call_chunk_{number}(place: i64, mut given: godot.Array) -> godot.Variant needs {{ godot.Engine }} {{"
        dispatch.append("\n".join([head, "    match place {", *arms, "        _ => godot.Variant.from(godot.Nil {})", "    }", "}"]))
    arms = [f"        {number} => call_chunk_{number}(index % {CHUNK}, mut given)" for number in range(len(chunks))]
    head = "fn BloodRunner.call_case(mut runner: BloodRunner, index: i64, shared: godot.Array) -> godot.Variant needs { godot.Engine } {"
    open_given = ["    let given = shared.retain()", "    defer godot.Array.release(move given)"]
    dispatch.append("\n".join([head, *open_given, f"    match index / {CHUNK} {{", *arms, "        _ => godot.Variant.from(godot.Nil {})", "    }", "}"]))
    outputs = {f"cases_{group}.blood": "\n\n".join(["namespace runner", *texts]) + "\n" for group, texts in groups.items()}
    outputs["cases.blood"] = "\n\n".join(["namespace runner", *dispatch]) + "\n"
    outputs["project/case_functions.tsv"] = "\n".join(counts) + "\n"
    rows = ["\t".join(cases.escape(cell) for cell in row) for row in writes]
    outputs["project/writes.tsv"] = "\n".join(rows) + "\n"
    return outputs


def main():
    api = model.load()
    outputs = {
        "values.blood": runner_blood(api),
        "project/typed_calls.gd": typed_calls(api),
        "project/samples.tsv": sample_rows(api),
        **case_files(api),
    }
    for name, text in outputs.items():
        (RUNNER / name).write_text(text, encoding="utf-8")
        print(f"conformance/runner/{name}: {len(text):,} bytes")


if __name__ == "__main__":
    main()
