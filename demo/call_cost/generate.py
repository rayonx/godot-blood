import sys
from pathlib import Path

METHODS = 20


def blood_source(classes, with_keys):
    lines = ["namespace call_cost", ""]
    for c in range(classes):
        lines.append(f"pub struct Cost{c} {{}}")
        if with_keys:
            lines.append(f"const KEY{c}: std.hot.BoxKey<Cost{c}> = godot.key<Cost{c}>()")
        for m in range(METHODS):
            lines.append(f"fn Cost{c}.m{m}(mut cost: Cost{c}, value: i64) -> i64 {{ value + {m} }}")
        lines.append(f"fn describe{c}(mut library: godot.Library) needs {{ godot.Engine }} {{")
        lines.append(f'    library.class("Cost{c}", "RefCounted", {{ => Cost{c} {{}} }}) {{ class =>')
        if with_keys:
            lines.append(f"        class.key(KEY{c})")
        lines += [f'        class.method1("m{m}", "value", Cost{c}.m{m})' for m in range(METHODS)]
        lines += ["    }", "}", ""]
    lines.append('@export("godot_blood_init")')
    lines.append("pub fn init(get_proc_address: u64, handle: u64, initialization: u64) -> u8 needs { godot.Engine } {")
    lines.append("    godot.run(get_proc_address, handle, initialization) { library =>")
    lines += [f"        describe{c}(mut library)" for c in range(classes)]
    lines += ["    }", "}", ""]
    return "\n".join(lines)


def script_source(classes):
    calls = [("first.m0", "first class, first method"), ("first.m19", "first class, last method")]
    calls += [("last.m0", "last class, first method"), ("last.m19", "last class, last method")]
    calls += [("script.m0", "GDScript method")]
    lines = ["extends SceneTree", "", "class ScriptCost extends RefCounted:"]
    lines += ["\tfunc m0(value: int) -> int:", "\t\treturn value", "", "func _init() -> void:"]
    lines += ["\tvar first := Cost0.new()", f"\tvar last := Cost{classes - 1}.new()", "\tvar script := ScriptCost.new()"]
    lines += ["\tvar total := 0", "\tvar start := 0", f"\tvar best: Array[float] = [{', '.join(['1e9'] * len(calls))}]"]
    lines.append("\tfor round in 15:")
    for index, (call, _) in enumerate(calls):
        lines.append("\t\tstart = Time.get_ticks_usec()")
        lines.append("\t\tfor i in 200_000:")
        lines.append(f"\t\t\ttotal += {call}(i)")
        lines.append(f"\t\tbest[{index}] = minf(best[{index}], (Time.get_ticks_usec() - start) / 200.0)")
    lines += [f'\tprint("%6.1f ns  {label}" % best[{index}])' for index, (_, label) in enumerate(calls)]
    lines += ["\tquit()", ""]
    return "\n".join(lines)


def main(target, classes, with_keys):
    package = Path(target) / "call_cost"
    project = Path(target) / "project"
    package.mkdir()
    (project / "bin").mkdir(parents=True)
    (project / ".godot").mkdir()
    (Path(target) / "workspace.blood").write_text('Workspace { members: ["godot", "call_cost"] }\n')
    (package / "call_cost.blood").write_text(blood_source(classes, with_keys))
    (package / "package.blood").write_text(
        'Package {\n    name: "call_cost"\n    version: "0.1.0"\n'
        '    deps: [Dep { name: "godot", source: .Path { path: "../godot" }, allow_ffi: true }]\n'
        '    ffi: Ffi { symbols: ["godot_blood_init"] }\n}\n'
    )
    (project / "project.godot").write_text('config_version=5\n\n[application]\n\nconfig/name="call cost"\n')
    (project / "call_cost.gdextension").write_text(
        '[configuration]\n\nentry_symbol = "godot_blood_init"\ncompatibility_minimum = "4.7"\n\n'
        '[libraries]\n\nlinux.x86_64 = "res://bin/libcall_cost.so"\n'
    )
    (project / ".godot" / "extension_list.cfg").write_text("res://call_cost.gdextension\n")
    (project / "call_cost.gd").write_text(script_source(classes))


main(sys.argv[1], int(sys.argv[2]), sys.argv[3] == "keys")
