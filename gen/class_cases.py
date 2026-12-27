import re
from dataclasses import dataclass

import api as model
import class_safety
import samples
from cases import signature

SECOND_SINGLETON = "the engine makes the only instance, and a second one replaces it or crashes the engine"
NO_INSTANCE = "abstract, and no class outside the editor that extends it can be created"
NOT_IN_DUMP = "the getter is not in the API dump, so a binding cannot look it up"
THIS_MACHINE = "describes the machine, not the engine"
HOW_STARTED = "depends on how the process was started"
LEAVES_CHANGED = "changes a singleton in a way that cannot be undone"
ON_A_THREAD = "finishes on another thread after the call returns"
LOADED_LIBRARIES = "lists what loaded libraries add, so the Blood runner changes the result"

EXCLUDED_METHODS = {
    "RefCounted.get_reference_count": "depends on how many references the caller holds",
    "ClassDB.get_class_list": LOADED_LIBRARIES,
    "GDExtensionManager.get_loaded_extensions": LOADED_LIBRARIES,
    **{
        f"OS.{name}": THIS_MACHINE
        for name in (
            "get_distribution_name", "get_executable_path", "get_memory_info", "get_model_name", "get_processor_count",
            "get_processor_name", "get_system_fonts", "get_unique_id", "get_version", "get_version_alias",
            "get_video_adapter_driver_info",
        )
    },
    **{f"OS.{name}": HOW_STARTED for name in ("get_stdin_type", "get_stdout_type", "get_stderr_type")},
    "OS.get_system_ca_certificates": THIS_MACHINE,
    "OS.has_feature": THIS_MACHINE,
    **{
        name: LEAVES_CHANGED
        for name in (
            "InputMap.add_action", "InputMap.erase_action", "InputMap.action_erase_event", "InputMap.action_erase_events",
            "InputMap.action_add_event", "InputMap.action_set_deadzone", "InputMap.load_from_project_settings",
            "ProjectSettings.clear", "ProjectSettings.set_setting",
            "TranslationServer.clear", "TranslationServer.add_translation", "TranslationServer.remove_domain",
            "TranslationServer.get_or_add_domain", "TranslationServer.set_locale",
            "Performance.add_custom_monitor",
            "Input.action_press", "Input.action_release", "Input.parse_input_event", "Input.add_joy_mapping",
            "AudioServer.add_bus_effect", "AudioServer.set_bus_layout", "AudioServer.set_bus_name",
            "AudioServer.set_enable_tagging_used_audio_streams",
            "EngineDebugger.register_profiler", "EngineDebugger.profiler_enable", "EngineDebugger.register_message_capture",
            "FileDialog.set_favorite_list", "FileDialog.set_recent_list", "FileDialog.set_get_icon_callback", "FileDialog.set_get_thumbnail_callback",
            "GLTFDocument.register_gltf_document_extension", "PortableCompressedTexture2D.set_keep_all_compressed_buffers",
            "RenderingServer.set_default_clear_color", "RenderingServer.request_frame_drawn_callback",
            "ResourceLoader.add_resource_format_loader", "ResourceLoader.set_abort_on_missing_resources",
            "XRServer.add_tracker",
            "XROrigin3D.set_world_scale", "SceneTree.set_physics_interpolation_enabled",
            "ResourceUID.add_id", "ResourceUID.set_id", "ResourceUID.remove_id", "Resource.set_id_for_path",
        )
    },
    "ResourceLoader.list_directory": "lists the test project's own files",
    "ResourceLoader.load_threaded_request": ON_A_THREAD,
    "ResourceLoader.load_threaded_get": ON_A_THREAD,
    "WorkerThreadPool.add_task": ON_A_THREAD,
    "WorkerThreadPool.add_group_task": ON_A_THREAD,
    "RenderingServer.call_on_render_thread": ON_A_THREAD,
    "IP.get_local_addresses": THIS_MACHINE,
    "IP.get_local_interfaces": THIS_MACHINE,
    "Control.force_drag": "leaves a drag preview on the root viewport that errors when freed",
    "Node.get_orphan_node_ids": "depends on what other nodes exist in the process",
}

RAW_POINTER = "takes a raw pointer, which GDScript cannot pass"
NOTHING_TO_READ = "runs without an error in both, but returns nothing and changes nothing a getter shows"
KEPT_PER_GOAL = 2
LONG_READS = {("Object", name) for name in ("get_method_list", "get_property_list", "get_signal_list", "get_incoming_connections")} | {("TextServer", "get_support_data"), ("Node", "get_groups")}
READS_NOTHING = "unchanged"
ALWAYS_READY = ("TextServer", "StreamPeer")
READ_LIMIT = 3
ATTEMPTS = 6
TRIVIAL = re.compile(r'null|false|-?[01]|-?0\.0|[&^]?""|NodePath\(""\)|\w*(\[\w+(, \w+)?\])?\(?(\[\]|\{\})?\)?|\w+\((0(\.0)?(, )?)+\)')

PARENT = "Node/Node"
CORE_CALLS = [
    ("Object", "is_class", "Node2D", "result", [('&"Node"',), ('&"Node3D"',)]),
    ("Object", "has_method", "Object", "result", [('&"get_class"',), ('&"missing"',)]),
    ("Object", "get_method_argument_count", "Object", "result", [('&"set_meta"',), ('&"get_class"',)]),
    ("Object", "has_signal", "Object", "result", [('&"script_changed"',), ('&"missing"',)]),
    ("Object", "has_user_signal", "Object", "result", [('&"script_changed"',)]),
    ("Object", "get", "Node2D", "result", [('&"scale"',), ('&"missing"',)]),
    ("Object", "get_indexed", "Node2D", "result", [('NodePath("scale:x")',)]),
    ("Object", "set", "Node2D", "Node2D.get_position", [('&"position"', "Vector2(3, -4)")]),
    ("Object", "set_indexed", "Node2D", "Node2D.get_position", [('NodePath("position:x")', "2.5")]),
    ("Object", "set_meta", "Object", "Object.get_meta_list", [('&"a"', "1"), ('&"b"', '[1, "x"]')]),
    ("Object", "get_meta", "Object", "result", [('&"a"', "7")]),
    ("Object", "has_meta", "Object", "result", [('&"a"',)]),
    ("Object", "add_user_signal", "Object", "Object.get_signal_list", [('"made"', "[]")]),
    ("Object", "set_block_signals", "Object", "Object.is_blocking_signals", [("true",), ("false",)]),
    ("Object", "set_message_translation", "Object", "Object.can_translate_messages", [("true",), ("false",)]),
    ("Object", "tr", "Object", "result", [('&"hello"', '&""')]),
    ("Object", "tr_n", "Object", "result", [('&"one"', '&"many"', "1", '&""'), ('&"one"', '&"many"', "3", '&""')]),
    ("Resource", "duplicate", "Resource", "result", [("false",), ("true",)]),
    ("Node", "add_child", "Node", "Node.get_child_count =false", [("@new Node2D", "false", "0"), ("@new Node2D", "false", "1")]),
    ("Node", "remove_child", PARENT, "Node.get_child_count =false", [("@child",)]),
    ("Node", "move_child", PARENT, "Node.get_child_count =false", [("@child", "0")]),
    ("Node", "get_child_count", PARENT, "result", [("false",)]),
    ("Node", "get_children", PARENT, "result", [("false",)]),
    ("Node", "get_child", PARENT, "result", [("0", "false")]),
    ("Node", "has_node", PARENT, "result", [('NodePath("Child")',), ('NodePath("Missing")',)]),
    ("Node", "get_node", PARENT, "result", [('NodePath("Child")',)]),
    ("Node", "get_node_or_null", PARENT, "result", [('NodePath("Child")',), ('NodePath("Missing")',)]),
    ("Node", "find_child", PARENT, "result", [('"Ch*"', "true", "false"), ('"Ch*"', "true", "true")]),
    ("Node", "find_children", PARENT, "result", [('"*"', '"Node"', "true", "false")]),
    ("Node", "is_ancestor_of", PARENT, "result", [("@child",), ("@new Node",)]),
    ("Node", "get_path_to", PARENT, "result", [("@child", "false")]),
    ("Node", "is_editable_instance", PARENT, "result", [("@child",)]),
    ("Node", "get_index", "Node", "result", [("false",)]),
    ("Node", "add_to_group", "Node", "Node.get_groups", [('&"enemies"', "false")]),
    ("Node", "is_in_group", "Node", "result", [('&"enemies"',)]),
    ("Node", "set_process", "Node", "Node.is_processing", [("true",), ("false",)]),
    ("Node", "set_physics_process", "Node", "Node.is_physics_processing", [("true",), ("false",)]),
    ("Node", "set_process_input", "Node", "Node.is_processing_input", [("true",), ("false",)]),
    ("Node", "set_multiplayer_authority", "Node", "Node.get_multiplayer_authority", [("7", "true")]),
    ("Node", "atr", "Node", "result", [('"hello"', '&""')]),
    ("Node2D", "rotate", "Node2D", "Node2D.get_rotation", [("0.5",), ("-2.25",)]),
    ("Node2D", "translate", "Node2D", "Node2D.get_position", [("Vector2(3, -4)",)]),
    ("Node2D", "global_translate", "Node2D", "Node2D.get_position", [("Vector2(3, -4)",)]),
    ("Node2D", "move_local_x", "Node2D", "Node2D.get_position", [("2.5", "false"), ("2.5", "true")]),
    ("Node2D", "move_local_y", "Node2D", "Node2D.get_position", [("2.5", "false"), ("2.5", "true")]),
    ("Node2D", "apply_scale", "Node2D", "Node2D.get_scale", [("Vector2(3, -4)",)]),
    ("Node2D", "look_at", "Node2D", "Node2D.get_rotation", [("Vector2(3, -4)",)]),
    ("Node2D", "get_angle_to", "Node2D", "result", [("Vector2(3, -4)",)]),
    ("Node2D", "to_local", "Node2D", "result", [("Vector2(3, -4)",)]),
    ("Node2D", "to_global", "Node2D", "result", [("Vector2(3, -4)",)]),
    ("Node3D", "rotate", "Node3D", "Node3D.get_transform", [("Vector3(0, 0.6, 0.8)", "0.5")]),
    ("Node3D", "rotate_object_local", "Node3D", "Node3D.get_transform", [("Vector3(0, 0.6, 0.8)", "0.5")]),
    ("Node3D", "rotate_x", "Node3D", "Node3D.get_transform", [("0.5",)]),
    ("Node3D", "rotate_y", "Node3D", "Node3D.get_transform", [("0.5",)]),
    ("Node3D", "rotate_z", "Node3D", "Node3D.get_transform", [("0.5",)]),
    ("Node3D", "translate", "Node3D", "Node3D.get_position", [("Vector3(1, -2, 3)",)]),
    ("Node3D", "translate_object_local", "Node3D", "Node3D.get_position", [("Vector3(1, -2, 3)",)]),
    ("Node3D", "scale_object_local", "Node3D", "Node3D.get_scale", [("Vector3(1, 2, 3)",)]),
    ("Node3D", "hide", "Node3D", "Node3D.is_visible", [()]),
]


class Classes:
    def __init__(self, api):
        self.api = api
        self.by_name = {c.name: c for c in api.classes}
        self.methods = {c.name: {m.name: m for m in c.methods} for c in api.classes}
        self.children = {}
        for c in api.classes:
            self.children.setdefault(c.inherits, []).append(c.name)
        self.enums = {f"{c.name}.{e.name}": e for c in api.classes for e in c.enums}
        self.enums.update({e.name: e for e in api.global_enums})

    def is_creatable(self, name):
        c = self.by_name[name]
        return c.is_instantiable and name not in self.api.singletons

    def target(self, name):
        if name in self.api.singletons:
            return "@" + name
        if self.by_name[name].is_instantiable:
            return name
        return next(self.creatable_children(name), None)

    def creatable_children(self, name):
        level = self.children.get(name, [])
        while level:
            yield from (n for n in level if self.is_creatable(n) and self.by_name[n].api_type == "core")
            level = [child for n in level for child in self.children.get(n, [])]

    def safe_choice(self, name):
        if name in samples.CLASS_CHOICES:
            return samples.CLASS_CHOICES[name]
        if self.by_name[name].is_instantiable:
            return name
        return next((n for n in self.creatable_children(name) if not class_safety.class_reason(n)), name)

    def chain(self, name):
        while name:
            yield name
            name = self.by_name[name].inherits if name in self.by_name else None

    def owner(self, name, method):
        while name and method not in self.methods[name]:
            name = self.by_name[name].inherits
        return name


def property_reads(classes):
    reads = {}
    for c in classes.api.classes:
        for p in c.properties:
            owner = classes.owner(c.name, p.getter)
            arguments = () if p.index is None else (str(p.index),)
            reads[f"{c.name}.{p.name}"] = (owner, p.getter, classes.target(c.name), arguments) if owner else None
    return reads


def is_plain_read(method):
    return method.is_const and not method.is_virtual and not method.is_vararg and not method.arguments and method.return_type


@dataclass(frozen=True)
class Goal:
    owner: str
    method: str
    target: str
    index: int | None = None
    getter: str | None = None


def index_first(values):
    return values[1:3] + values[:1] + values[3:]


def argument_pool(classes, owner, method, argument):
    type_name, name = argument.type, argument.name
    prefix, _, inner = type_name.partition("::")
    if prefix in ("enum", "bitfield") and inner in classes.enums:
        return [str(value) for value in index_first(sorted(set(classes.enums[inner].values.values())))[:6]]
    if prefix in ("enum", "bitfield"):
        return samples.CLASS_POOLS["int"]
    if prefix == "typedarray" and inner in classes.by_name:
        return [f"@array {inner} {classes.safe_choice(inner)}", f"Array[{inner}]([])"]
    if prefix == "typedarray":
        filled = "RID(5)" if inner == "RID" else samples.CLASS_POOLS.get(inner, samples.TARGETS.get(inner, [""])[1:])[0]
        return [f"Array[{inner}]([{filled}])", f"Array[{inner}]([])"]
    if type_name in classes.by_name:
        choice = classes.safe_choice(type_name)
        return ["null"] if class_safety.class_reason(choice) else [f"@ready {choice}", "null"]
    if type_name == "RID":
        servers = samples.SERVER_RIDS.get(owner, {})
        found = [makers[name] for start, makers in servers.items() if method.name.startswith(start) and name in makers]
        return [f"@rid {found[-1]}", "RID()"] if found else ["RID(5)", "RID()"]
    fixed = [value for (fixed_owner, start), (fixed_name, value) in samples.CLASS_FIXED.items() if owner == fixed_owner and method.name.startswith(start) and name == fixed_name]
    if fixed:
        return fixed
    named = next((pool for kind, pattern, pool in samples.CLASS_NAMED if kind == type_name and re.fullmatch(pattern, name)), None)
    return named or samples.CLASS_POOLS.get(type_name) or samples.TARGETS[type_name][1:] + samples.TARGETS[type_name][:1]


def is_place(argument):
    return argument.type in ("int", "RID", "StringName") and argument.name not in ("value", "size", "amount", "width", "height")


def default_text(argument):
    if argument.type == "float" and not re.search(r"[.e]", argument.default):
        return argument.default + ".0"
    return argument.default


def attempt_sets(classes, goal, method):
    pools = [argument_pool(classes, goal.owner, method, a) for a in method.arguments]
    if goal.index is not None:
        pools[0] = [str(goal.index)]
    places = [is_place(a) and i < len(pools) - 1 for i, a in enumerate(method.arguments)]
    sets = [tuple(pool[0] for pool in pools)]
    sets.append(tuple(pool[0] if a.default is None else default_text(a) for a, pool in zip(method.arguments, pools)))
    sets += [tuple(pool[0 if place else step % len(pool)] for pool, place in zip(pools, places)) for step in (1, 2)]
    sets.append(tuple(pool[i % len(pool)] for i, pool in enumerate(pools)))
    sets += [tuple(pool[step % len(pool)] for pool in pools) for step in (1, 2, 3)]
    sets.append(tuple(pool[-1] for pool in pools))
    return list(dict.fromkeys(sets))[:ATTEMPTS + (2 if len(pools) > 1 else 0)]


def getter_names(name):
    return {name.replace("set_", start, 1) for start in ("get_", "is_", "has_", "")} if "set_" in name else set()


def matching_reads(classes, goal, method):
    if method.is_const and method.return_type:
        return [READS_NOTHING]
    given = {(a.name, a.type): i for i, a in enumerate(method.arguments)}
    first, found = [], []
    for name in classes.chain(goal.target if goal.target in classes.by_name else goal.owner):
        for m in classes.by_name[name].methods:
            if not m.is_const or m.is_virtual or m.is_vararg or m.is_static or not m.return_type or not m.arguments:
                continue
            is_own = goal.getter == f"{name}.{m.name}"
            if f"{name}.{m.name}" in EXCLUDED_METHODS or m.name == method.name or class_safety.reason(classes.by_name[name], m):
                continue
            places = [i for i in range(len(m.arguments))] if is_own else [given.get((a.name, a.type)) for a in m.arguments]
            if None not in places:
                read = " ".join([f"{name}.{m.name}", *map(str, places)])
                (first if is_own or m.name in getter_names(method.name) else found).append(read)
    if goal.getter and goal.index is None:
        first = [goal.getter]
    return first or found


def snapshot_reads(kept):
    plain = [(row[2], row[3]) for row in kept if row[1] != "create" and row[8] == "result" and len(row) == 10]
    return [read for read in dict.fromkeys(plain) if read not in LONG_READS]


def property_goals(classes):
    goals = {}
    for c in classes.api.classes:
        for p in c.properties:
            setter, getter = classes.owner(c.name, p.setter), classes.owner(c.name, p.getter)
            if setter and getter:
                goals[f"{c.name}.{p.name}"] = Goal(setter, p.setter, classes.target(c.name) or c.name, p.index, f"{getter}.{p.getter}")
    return goals


def find_goals(classes, called):
    excluded = {}
    goals = dict.fromkeys(property_goals(classes).values())
    reached = {(g.owner, g.method) for g in goals}
    for c in classes.api.classes:
        for m in c.methods:
            if not m.is_virtual and (c.name, m.name) not in called | reached:
                goals[Goal(c.name, m.name, classes.target(c.name) or c.name)] = None
    kept = []
    for goal in goals:
        method = classes.methods[goal.owner][goal.method]
        reason = EXCLUDED_METHODS.get(f"{goal.owner}.{goal.method}") or class_safety.reason(classes.by_name[goal.owner], method, goal.target)
        if any(a.type.endswith("*") for a in method.arguments):
            reason = reason or RAW_POINTER
        if reason:
            excluded[goal] = reason
        else:
            kept.append(goal)
    return kept, excluded


def attempts(classes, goal, number):
    method = classes.methods[goal.owner][goal.method]
    reads = matching_reads(classes, goal, method)
    ready = goal.target
    if ready == goal.owner or not classes.by_name[goal.owner].is_instantiable:
        ready = classes.safe_choice(goal.owner) if goal.target == classes.target(goal.owner) or goal.target == goal.owner else goal.target
    if method.is_static:
        targets = [""]
    elif goal.target.startswith("@"):
        targets = [goal.target]
    elif classes.target(goal.target) is None or goal.owner in ALWAYS_READY or class_safety.class_reason(goal.target):
        targets = [f"ready {ready}"]
    else:
        targets = [goal.target, f"ready {ready}"]
    kind = "static_method" if method.is_static else "singleton_method" if goal.target.startswith("@") else "class_method"
    rows = []
    for given in attempt_sets(classes, goal, method):
        for target in targets:
            types = signature(method.arguments, given)
            key = f"try.{number}.{len(rows)}"
            rows.append([key, kind, goal.owner, goal.method, "", method.hash, method.return_type or "void", types, ";".join(reads), target, *given])
    return rows


def is_informative(result, changed):
    return bool(changed) or TRIVIAL.fullmatch(result) is None


def choose(goal, method, tried):
    good = [(row, answer) for row, answer in tried if answer[0] == "ok"]
    if goal.getter:
        read = [(row, answer) for row, answer in good if answer[2].split(";")[0].split(" ")[0] == goal.getter]
        good = read or good
    good.sort(key=lambda pair: not is_informative(pair[1][1], pair[1][2]))
    chosen = []
    for row, (_, result, changed) in good[:KEPT_PER_GOAL]:
        parts = ["result"] if method.return_type else []
        parts += changed.split(";")[:READ_LIMIT] if changed else []
        chosen.append([*row[:8], ";".join(parts) or "none", *row[9:]])
    return chosen


def is_solved(goal, tried):
    good = [answer for _, answer in tried if answer[0] == "ok"]
    if goal.getter:
        good = [answer for answer in good if answer[2].split(";")[0].split(" ")[0] == goal.getter]
    return sum(is_informative(answer[1], answer[2]) for answer in good) >= KEPT_PER_GOAL


def build(api):
    classes = Classes(api)
    rows = []
    excluded = {}
    numbers = {}
    seen = set()

    def add(owner, name, target, arguments=(), observe="result"):
        call = (owner, name, target, arguments, observe)
        if call in seen:
            return
        seen.add(call)
        method = classes.methods[owner][name]
        number = numbers[owner, name] = numbers.get((owner, name), -1) + 1
        key = f"e.{owner}.{name}.{number}"
        if f"{owner}.{name}" in EXCLUDED_METHODS:
            excluded[key] = EXCLUDED_METHODS[f"{owner}.{name}"]
        elif target is None:
            excluded[key] = NO_INSTANCE
        else:
            kind = "singleton_method" if target.startswith("@") else "class_method"
            types = signature(method.arguments, arguments)
            rows.append([key, kind, owner, name, "", method.hash, method.return_type or "void", types, observe, target, *arguments])

    get_class = classes.methods["Object"]["get_class"].hash
    for c in api.classes:
        if c.is_instantiable:
            if classes.is_creatable(c.name):
                rows.append([f"n.{c.name}.0", "create", "Object", "get_class", "", get_class, "String", "", "result", c.name])
            else:
                excluded[f"n.{c.name}.0"] = SECOND_SINGLETON
        for m in c.methods:
            if is_plain_read(m):
                add(c.name, m.name, classes.target(c.name))
    for name, read in property_reads(classes).items():
        if read:
            add(*read)
        else:
            excluded[f"q.{name}"] = NOT_IN_DUMP
    for owner, name, target, observe, sets in CORE_CALLS:
        for arguments in sets:
            add(owner, name, target, arguments, observe)
    return rows, excluded, numbers


def number_cases(classes, tried, numbers):
    rows = {}
    for goal, answers in tried.items():
        for row in choose(goal, classes.methods[goal.owner][goal.method], answers):
            rows.setdefault(tuple(row[1:]), row)
    for row in rows.values():
        key = row[2], row[3]
        numbers[key] = numbers.get(key, -1) + 1
        row[0] = f"e.{row[2]}.{row[3]}.{numbers[key]}"
    return list(rows.values())


def explain(classes, kept, excluded, failed, denied, tried, numbers):
    compared = {(row[2], row[3]) for row in kept if row[8] != "none"}
    only_ran = {(row[2], row[3]) for row in kept if row[8] == "none"} - compared
    methods = {f"e.{c.name}.{m.name}": (c.name, m.name) for c in classes.api.classes for m in c.methods}
    everything = {**excluded, **failed}
    reasons = {key: reason for key, reason in everything.items() if methods.get(key.rpartition(".")[0]) not in compared}
    explained = {methods[key.rpartition(".")[0]] for key in reasons if key.startswith("e.")}
    for goal, reason in denied.items():
        if (goal.owner, goal.method) not in compared:
            reasons[f"e.{goal.owner}.{goal.method}.0"] = reason
    for goal, answers in tried.items():
        name = goal.owner, goal.method
        errors = [answer[1] if answer[1] != "cannot be created: " else NO_INSTANCE for _, answer in answers if answer[0] == "error"]
        if name in only_ran:
            reasons[f"e.{goal.owner}.{goal.method}.0"] = NOTHING_TO_READ
        elif name not in compared and errors and (name not in explained or failed.get(f"e.{goal.owner}.{goal.method}.0") is None):
            reasons[f"e.{goal.owner}.{goal.method}.0"] = errors[1 if len(errors) > 1 else 0]
    return {key: re.sub(r"<(\w+)#\d+>", r"<\1>", reason) for key, reason in reasons.items()}


def summary(classes, kept):
    resolvable = {(c.name, m.name) for c in classes.api.classes for m in c.methods if not m.is_virtual}
    compared = {(row[2], row[3]) for row in kept if row[8] != "none"}
    only_ran = {(row[2], row[3]) for row in kept if row[8] == "none"} - compared
    goals = property_goals(classes)
    written = set()
    for row in kept:
        reads = [part for part in row[8].split(";") if part not in ("result", "none")]
        if reads:
            index = int(row[10]) if len(reads[0].split(" ")) > 1 and row[10].lstrip("-").isdigit() else None
            written.add((row[2], row[3], index, reads[0].split(" ")[0]))
    paired = {name for name, goal in goals.items() if (goal.owner, goal.method, goal.index, goal.getter) in written}
    yield f"engine class methods with a compared case: {len(compared)} of {len(resolvable)}"
    yield f"engine class methods that only run in both: {len(only_ran)}"
    yield f"properties set and read back changed: {len(paired)} of {len(goals)} with a setter and a getter, {sum(len(c.properties) for c in classes.api.classes)} in all"


def main():
    api = model.load()
    rows, excluded, _ = build(api)
    classes = Classes(api)
    goals, denied = find_goals(classes, {(row[2], row[3]) for row in rows})
    print(f"candidate class cases: {len(rows)}")
    print(f"excluded before running: {len(excluded) + len(denied)}")
    print(f"goals: {len(goals)}, attempts: {sum(len(attempts(classes, goal, i)) for i, goal in enumerate(goals))}")


if __name__ == "__main__":
    main()
