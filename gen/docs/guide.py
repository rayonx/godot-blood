import html
from docs.bbcode import code_block, highlight_blood


def heading(level, anchor, title):
    return f'<h{level} id="{anchor}">{html.escape(title)}<a class="anchor" href="#{anchor}">#</a></h{level}>'


CALLOUT_ICONS = {
    "note": '<svg class="callout-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/></svg>',
    "warn": '<svg class="callout-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><path d="M12 9v4"/><path d="M12 17h.01"/></svg>',
    "danger": '<svg class="callout-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="m15 9-6 6"/><path d="m9 9 6 6"/></svg>',
}


def callout(kind, title, body_html):
    icon = CALLOUT_ICONS.get(kind, CALLOUT_ICONS["note"])
    return (
        f'<div class="callout callout-{kind}">{icon}'
        f'<div class="callout-body"><div class="callout-title">{html.escape(title)}</div>{body_html}</div></div>'
    )


def api_item(anchor, sig, body_html, meta="", type_links=None):
    sig_html = highlight_blood(sig, type_links=type_links)
    meta_html = f'<span class="item-meta">{meta}</span>' if meta else ""
    return (
        f'<div class="item" id="{anchor}">'
        f'<div class="item-head"><span class="item-sig">{sig_html}</span>'
        f'<span class="item-meta">{meta_html}<a class="anchor" href="#{anchor}">#</a></span></div>'
        f'<div class="item-body">{body_html}</div></div>'
    )


def build_index(type_links, stats):
    quick_start = """namespace demo

pub struct Mover {
    body: godot.Node2D
    speed: f64
}

const MOVER: std.hot.BoxKey<Mover> = godot.key<Mover>()

fn Mover.new() -> Mover needs { godot.Engine } {
    Mover {
        body: godot.Node2D.from_address(godot.this().pointer())
        speed: 120.0
    }
}

fn Mover.ready(mut mover: Mover) needs { godot.Engine } {
    let body = mover.body
    let marker = godot.Node2D.new()
    marker.as_node().set_name("Marker")
    godot.lend(mut mover) { => body.as_node().add_child(marker) }
}

fn Mover.process(mut mover: Mover, delta: f64) needs { godot.Engine } {
    let position = mover.body.get_position()
    position.x += (mover.speed * delta).to_f32()
    mover.body.set_position(position)
    godot.emit(mut mover, "moved", [godot.arg(position.x.to_f64())])
}

@export("godot_blood_init")
pub fn init(get_proc_address: u64, handle: u64, initialization: u64) -> u8 needs { godot.Engine } {
    godot.run(get_proc_address, handle, initialization) { library =>
        library.class("Mover", "Node2D", Mover.new) { class =>
            class.key(MOVER)
            godot.Node.on_ready(mut class, Mover.ready)
            godot.Node.on_process(mut class, Mover.process)
            class.property_hinted(
                "speed",
                godot.PROPERTY_HINT_RANGE,
                "0,500,1",
                { mover => mover.speed },
                { mover, value => mover.speed = value },
            )
            class.signal("moved") { signal =>
                signal.argument<f64>("x")
            }
        }
        library.startup() {
            godot.print("Mover extension loaded")
        }
    }
}"""

    toc = [
        ("overview", "Overview"),
        ("quick-start", "Quick start"),
        ("modules", "Modules"),
        ("safety", "Safety and checks"),
        ("conformance", "Conformance & performance"),
        ("limits", "Versions & limits"),
    ]

    body = f"""
<div class="stat-strip">
  <div class="stat-box"><div class="stat-val">{stats["classes"]:,}</div><div class="stat-label">Engine classes</div></div>
  <div class="stat-box"><div class="stat-val">{stats["builtins"]}</div><div class="stat-label">Builtin types + Variant</div></div>
  <div class="stat-box"><div class="stat-val">{stats["methods"]:,}</div><div class="stat-label">Engine methods</div></div>
  <div class="stat-box"><div class="stat-val">{stats["virtuals"]:,}</div><div class="stat-label">Typed on_&lt;virtual&gt; helpers</div></div>
  <div class="stat-box"><div class="stat-val">{stats["utilities"]}</div><div class="stat-label">Utility functions</div></div>
  <div class="stat-box"><div class="stat-val">29,710 / 29,710</div><div class="stat-label">Oracle conformance pass</div></div>
</div>

{heading(2, "overview", "Overview")}
<p><code>godot-blood</code> is a full GDExtension binding for <strong>Godot 4.8</strong> written in <strong>Blood 0.0.23</strong>.
It exposes every Godot utility function, builtin type, global enum, and engine class directly to Blood through two packages in the shared <code>godot</code> namespace: <code>godot</code> (hand-written runtime + builtins + globals) and <code>godot_classes</code> (generated engine classes).</p>
<p>New to the binding or coming from Rust's <code>gdext</code>? Read the <a href="concepts.html">Concepts &amp; Design Guide</a> first, including the <a href="concepts.html#coming-from-gdext">Coming from gdext</a> reference table.</p>

{heading(2, "quick-start", "Quick start")}
<p>Register a Blood class extending <code>Node2D</code>, attach typed virtual callbacks, export a ranged Inspector property, emit a signal, and lend mutable state across re-entrant engine calls:</p>
{code_block(quick_start, "blood", type_links=type_links)}
<p>See <a href="init.html#package-setup"><code>package.blood</code> setup</a> for the required <code>ffi</code> symbol export and dependency flags.</p>

{heading(2, "modules", "Modules")}
<h3>Godot API</h3>
<div class="grid-cards">
  <a class="card" href="classes/index.html"><div class="card-title">classes</div><div class="card-desc">All {stats["classes"]:,} engine classes (<code>Object</code>, <code>Node</code>, <code>Node2D</code>, <code>Resource</code>, 41 singletons), methods, properties, signals, and typed <code>on_&lt;virtual&gt;</code> callbacks.</div></a>
  <a class="card" href="builtin/index.html"><div class="card-title">builtin</div><div class="card-desc">All 38 Godot builtin types (<code>Vector2</code>, <code>Basis</code>, <code>Color</code>, <code>GString</code>, <code>Array</code>, <code>Dictionary</code>, packed arrays) plus <code>Variant</code>.</div></a>
  <a class="card" href="global.html"><div class="card-title">global</div><div class="card-desc">114 Godot utility functions (plus 12 <code>_with</code> variadic forms), 22 global enums &amp; bitfields, and 11 global integer constants.</div></a>
</div>

<h3>Framework &amp; Guide</h3>
<div class="grid-cards">
  <a class="card" href="concepts.html"><div class="card-title">concepts</div><div class="card-desc">Memory model, linear ownership, re-entrancy, deferred destruction, traps, naming conventions, and Coming from gdext.</div></a>
  <a class="card" href="init.html"><div class="card-title">init</div><div class="card-desc">Extension entry point <code>godot.run</code>, <code>Library</code>, <code>Library.class</code>, <code>Library.startup</code>, <code>godot.Engine</code>, and <code>package.blood</code>.</div></a>
  <a class="card" href="register.html"><div class="card-title">register</div><div class="card-desc"><code>Class&lt;T&gt;</code> registration: <code>method0..10</code>, <code>static0..10</code>, <code>defaults</code>, properties with hints &amp; groups, signals, constants, enums, and virtuals.</div></a>
  <a class="card" href="instance.html"><div class="card-title">instance</div><div class="card-desc">Inside a Blood method: <code>godot.this</code>, <code>godot.lend</code>, <code>godot.emit</code>, and <code>godot.with_parent</code>.</div></a>
  <a class="card" href="obj.html"><div class="card-title">obj</div><div class="card-desc"><code>Object</code>, <code>Null</code>/<code>NULL</code>, <code>Handle</code>, <code>EngineObject</code>, <code>Is&lt;Class&gt;</code> markers, <code>cast</code>, and <code>as_&lt;parent&gt;</code>.</div></a>
  <a class="card" href="meta.html"><div class="card-title">meta</div><div class="card-desc"><code>Value</code>, <code>Convert</code>, <code>Argument</code>, <code>Text</code>, <code>Arg</code>, <code>Variant</code> conversions, string helpers, and bulk packed-array slices.</div></a>
  <a class="card" href="internals.html"><div class="card-title">internals</div><div class="card-desc">Low-level symbols public only for generated bindings (<code>VirtualCall</code>, <code>Passed</code>, <code>Classes</code>, <code>find_*</code>, <code>raw_words</code>). Not for game code.</div></a>
</div>

{heading(2, "safety", "Safety and checks")}
<div class="table-wrap"><table>
  <thead><tr><th>Property</th><th>Guarantee in godot-blood</th></tr></thead>
  <tbody>
    <tr><td><strong>Reference-counted ownership</strong></td><td><code>RefCounted</code> subclasses and owning builtins (<code>GString</code>, <code>Array</code>, <code>Dictionary</code>, <code>Variant</code>, packed arrays, etc.) are Blood <code>linear</code> structs. Forgetting <code>release()</code> is a compile-time error.</td></tr>
    <tr><td><strong>Virtual callback signatures</strong></td><td>Generated <code>Class.on_&lt;virtual&gt;</code> helpers check the Godot method hash at bind time and marshal/release owning arguments automatically.</td></tr>
    <tr><td><strong>Self-destruction during callbacks</strong></td><td>Active calls are reference-counted per Blood instance; freeing an object inside <code>godot.lend</code> defers Blood state teardown until the outermost call returns.</td></tr>
    <tr><td><strong>Re-entrancy</strong></td><td>Calling back into the same Blood instance without <code>godot.lend</code> is rejected cleanly (logs <code>Blood object is not available</code> and returns a default value instead of corrupting state).</td></tr>
    <tr><td><strong>Manually managed handles</strong></td><td><code>Node</code> and other non-refcounted handles are <code>Copy</code> and do <strong>not</strong> check liveness on every call. Never call <code>godot.is_instance_valid(obj)</code> on a freed handle; store <code>get_instance_id()</code> and check <code>godot.is_instance_id_valid(id)</code> instead.</td></tr>
  </tbody>
</table></div>

{heading(2, "conformance", "Conformance & performance")}
<p>The conformance suite compares Blood calls with Godot 4.8 on the same host.</p>
<ul>
  <li><strong>29,710 / 29,710</strong> oracle conformance calls match Godot (6,964 builtin &amp; utility calls with zero leaks + 22,746 engine class calls covering 836 instantiated classes, 4,139 read properties, 3,928 set-and-read-back properties, and 12,066 compared methods).</li>
  <li><strong>57 / 57</strong> live scene integration checks pass in <code>demo/run.sh</code> (lifecycle callbacks, properties, hints, defaults, signals, <code>_notification</code>, <code>_to_string</code>, <code>RefCounted</code> virtuals, Blood-extends-Blood inheritance, and deferred self-free during <code>lend</code>).</li>
  <li><strong>Godot 4.7.2 benchmarks</strong> (best of 3 runs, ms, lower is better): <code>nearest</code> 25.1 ms vs 1,804 ms GDScript (~72&times; faster); <code>nodes</code> 83.9 ms vs 533 ms GDScript (~6.4&times; faster); <code>bulk</code> 4.7 ms vs 298 ms GDScript (~64&times; faster).</li>
</ul>

{heading(2, "limits", "Versions & limits")}
<ul>
  <li><strong>Target engine:</strong> Godot 4.8 (<code>float_64</code> build configuration, Linux x86_64).</li>
  <li><strong>Compiler:</strong> Blood 0.0.23.</li>
  <li><strong>Known limits:</strong> Blood objects are bound to the thread that created them; <code>tool</code> / editor-mode script execution and <code>#[rpc]</code> declaration attributes are not built yet; after a Blood trap inside a callback, that object remains unusable and live Godot values in the trapped frame leak.</li>
</ul>
"""
    return {
        "file": "index.html",
        "title": "godot-blood — API Documentation",
        "heading": "godot-blood",
        "kind_prefix": "Crate",
        "lead": "GDExtension bindings for Godot 4.8 in Blood 0.0.23.",
        "toc": toc,
        "body": body,
        "search": [("M", "index", "overview")],
    }


def build_concepts(type_links):
    ownership_code = """fn inspect_path(node: godot.Node) -> str needs { godot.Engine } {
    let path = node.get_path()
    defer path.release()
    let text = path.to_gstring()
    defer text.release()
    text.to_str()
}"""

    lend_code = """fn Rover.ready(mut rover: Rover) needs { godot.Engine } {
    let body = rover.body
    let wheel = godot.Node2D.new()
    wheel.as_node().set_name("Wheel")
    godot.lend(mut rover) { => body.as_node().add_child(wheel) }
}"""

    basis_code = """let b = godot.Basis {
    row_x: godot.Vector3 { x: 1.0, y: 0.0, z: 0.0 }
    row_y: godot.Vector3 { x: 0.0, y: 1.0, z: 0.0 }
    row_z: godot.Vector3 { x: 0.0, y: 0.0, z: 1.0 }
}"""

    toc = [
        ("type-categories", "Type categories"),
        ("ownership", "Ownership & linear types"),
        ("reentrancy", "Re-entrancy & deferred free"),
        ("traps-and-errors", "Errors, traps & threads"),
        ("builtin-design", "Builtin design & Basis"),
        ("inheritance", "Inheritance & as_<parent>()"),
        ("naming", "GDScript to Blood naming"),
        ("coming-from-gdext", "Coming from gdext"),
    ]

    body = f"""
{heading(2, "type-categories", "Type categories")}
<p>Every Godot value in Blood falls into one of four storage and ownership categories:</p>
<div class="table-wrap"><table>
  <thead><tr><th>Category</th><th>Blood kind</th><th>Examples</th><th>Cleanup</th></tr></thead>
  <tbody>
    <tr><td><strong>Plain math &amp; primitive values</strong></td><td><code>@derive(Copy, Eq)</code> struct or scalar</td><td><code>bool</code>, <code>i64</code>, <code>f64</code>, <a href="builtin/Vector2.html"><code>Vector2</code></a>, <a href="builtin/Vector3.html"><code>Vector3</code></a>, <a href="builtin/Transform3D.html"><code>Transform3D</code></a>, <a href="builtin/Basis.html"><code>Basis</code></a>, <a href="builtin/Color.html"><code>Color</code></a>, <a href="builtin/RID.html"><code>RID</code></a></td><td>None (copied by value)</td></tr>
    <tr><td><strong>Owning builtins</strong></td><td><code>linear struct</code></td><td><a href="builtin/GString.html"><code>GString</code></a>, <a href="builtin/StringName.html"><code>StringName</code></a>, <a href="builtin/NodePath.html"><code>NodePath</code></a>, <a href="builtin/Array.html"><code>Array</code></a>, <a href="builtin/Dictionary.html"><code>Dictionary</code></a>, <a href="builtin/Callable.html"><code>Callable</code></a>, <a href="builtin/Signal.html"><code>Signal</code></a>, packed arrays, <a href="builtin/Variant.html"><code>Variant</code></a></td><td>Must call <code>.release()</code> (enforced by Blood's linear checker)</td></tr>
    <tr><td><strong>Reference-counted classes</strong></td><td><code>linear struct</code></td><td><a href="classes/RefCounted.html"><code>RefCounted</code></a>, <a href="classes/Resource.html"><code>Resource</code></a>, <a href="classes/Image.html"><code>Image</code></a>, <a href="classes/InputEvent.html"><code>InputEvent</code></a>, <a href="classes/FileAccess.html"><code>FileAccess</code></a></td><td>Must call <code>.release()</code>; clone a reference with <code>.retain()</code></td></tr>
    <tr><td><strong>Manually managed classes &amp; singletons</strong></td><td><code>@derive(Copy, Eq)</code> struct</td><td><a href="classes/Object.html"><code>Object</code></a>, <a href="classes/Node.html"><code>Node</code></a>, <a href="classes/Node2D.html"><code>Node2D</code></a>, <a href="classes/Node3D.html"><code>Node3D</code></a>, <a href="classes/Input.html"><code>Input</code></a>, <a href="classes/EngineSingleton.html"><code>EngineSingleton</code></a></td><td>Engine or scene tree owns them, or call <code>.free()</code> / <code>queue_free()</code></td></tr>
  </tbody>
</table></div>

{heading(2, "ownership", "Ownership & linear types")}
<p>Blood has no implicit destructors. Instead, every Godot type with a destructor or reference count is declared <code>linear</code>. The compiler rejects any code path that forgets to consume it via <code>.release()</code> (or move it into a return value or <a href="meta.html#fn-variant-from"><code>Variant.from</code></a>).</p>
<p>Use <code>defer value.release()</code> immediately after acquisition so every early return cleans up cleanly:</p>
{code_block(ownership_code, "blood", type_links=type_links)}
<p><strong>Borrowed callback arguments:</strong> Arguments passed into registered Blood methods (<code>methodN</code>, <code>staticN</code>, <code>on_&lt;virtual&gt;</code>) are borrowed for the duration of the call and released by the binding when the method returns. Call <code>.retain()</code> if you want to store an argument in your struct or return it.</p>
<p><strong>Returning a RefCounted object through Variant:</strong> When returning a <code>RefCounted</code> handle from a Blood method, wrap <code>x.as_object()</code> in <a href="meta.html#fn-variant-from"><code>godot.Variant.from</code></a> and still release <code>x</code> locally:</p>
{code_block("""fn make_counted() -> godot.Variant needs { godot.Engine } {
    let obj = godot.RefCounted.new()
    defer obj.release()
    godot.Variant.from(obj.as_object())
}""", "blood", type_links=type_links)}

{heading(2, "reentrancy", "Re-entrancy & deferred free")}
<p>When Godot calls a method on your Blood class, the binding moves your struct out of its runtime box and passes <code>mut T</code> to your function. While your function holds <code>mut T</code>, the box is empty. If you call into Godot and Godot synchronously calls back into the <em>same</em> object (for example <code>add_child</code> triggering notifications, or emitting a signal connected to the same node), you must temporarily return your state to the box with <a href="instance.html#fn-lend"><code>godot.lend</code></a>:</p>
{code_block(lend_code, "blood", type_links=type_links)}
<ul>
  <li>Without <code>lend</code>, the re-entrant call does not corrupt memory — the binding logs <code>Blood object is not available</code> and returns a zero/default value.</li>
  <li><a href="instance.html#fn-emit"><code>godot.emit</code></a> calls <code>lend</code> automatically around <code>emit_signal</code>.</li>
  <li><strong>Deferred self-destruction:</strong> Each Blood instance tracks an active call depth counter. If Godot frees the object while your code is inside <code>lend</code>, the C++ side finishes freeing while your Blood state stays alive until the outermost Blood call finishes returning, then frees cleanly. After a self-free inside <code>lend</code>, <a href="instance.html#fn-this"><code>godot.this()</code></a> returns a null <code>Object</code>.</li>
</ul>

{heading(2, "traps-and-errors", "Errors, traps & threads")}
{callout("warn", "No Result-based Variant conversion errors", "<p><code>godot-blood</code> does not return <code>Result</code> from <code>Variant.to</code> or engine calls. Calling a method on a null handle logs a Godot error and returns a default value. Reading a non-object <code>Variant</code> as <code>Object</code> returns a null <code>Object</code>.</p>")}
<ul>
  <li><strong>Traps:</strong> If Blood code traps (e.g. out-of-bounds index) inside a callback, the binding catches the unwind, logs an error to Godot, and returns a default value. That specific Blood instance stays unusable afterwards and any live Godot values held in the trapped stack frame leak.</li>
  <li><strong>Thread safety:</strong> A Blood instance may only be called on the thread that created it. Lazy class/method lookup caches use C11 <code>_Atomic</code> operations for safe initialization.</li>
</ul>

{heading(2, "builtin-design", "Builtin design & Basis")}
<ul>
  <li><strong>Copyable math structs</strong> expose public Blood fields matching Godot's C layout (<code>Vector2.x</code>, <code>Color.r</code>, <code>Transform3D.basis</code>, etc.), so math runs natively in Blood with zero FFI overhead.</li>
  <li><strong><code>Basis</code> stores rows, not columns:</strong> <a href="builtin/Basis.html"><code>godot.Basis</code></a> has fields <code>row_x</code>, <code>row_y</code>, <code>row_z</code> matching Godot's internal memory layout. In GDScript, <code>basis.x</code> is the first <em>column</em>. Use the generated member methods <code>Basis.x(b)</code> / <code>Basis.set_x(mut b, v)</code> when you want GDScript's column accessors.</li>
  <li><strong>Text polymorphism:</strong> Functions accepting Godot strings take a generic <code>&lt;A: ?Discard + godot.Text&gt;</code>, so you can pass a Blood <code>str</code> literal directly (<code>node.set_name("Player")</code>) as well as <code>GString</code>, <code>StringName</code>, or <code>NodePath</code>.</li>
</ul>
{code_block(basis_code, "blood", type_links=type_links)}

{heading(2, "inheritance", "Inheritance & as_<parent>()")}
<p>Every engine class generates zero-cost upcast helpers <code>as_&lt;parent&gt;()</code> for every ancestor up to <code>Object</code> (e.g. <code>sprite.as_node2d()</code>, <code>sprite.as_node()</code>, <code>sprite.as_object()</code>). For <code>RefCounted</code> classes, <code>as_&lt;parent&gt;()</code> returns a borrowed <code>view godot.&lt;Parent&gt;</code> so it never increments or steals the reference count.</p>
<p>To keep generated package sizes compact, <strong>17 heavily used classes</strong> listed in <code>classes/inherited.txt</code> (<code>AnimationPlayer</code>, <code>Area2D</code>, <code>AudioStreamPlayer</code>, <code>Button</code>, <code>Camera2D</code>, <code>Camera3D</code>, <code>CharacterBody2D</code>, <code>CharacterBody3D</code>, <code>CollisionShape2D</code>, <code>Control</code>, <code>Label</code>, <code>MeshInstance3D</code>, <code>Node</code>, <code>Node2D</code>, <code>Node3D</code>, <code>Sprite2D</code>, <code>Timer</code>) also generate direct forwarding methods for all ancestor methods. On other classes, call <code>x.as_&lt;parent&gt;().method(...)</code>.</p>
<p>Every class that appears as a parameter type also defines a marker trait <code>Is&lt;Class&gt;</code> implemented by itself, all subclasses, and <code>godot.Null</code>, so methods like <code>node.add_child(child)</code> accept any <code>Node</code> subclass or <code>godot.NULL</code> directly without casting.</p>

{heading(2, "naming", "GDScript to Blood naming")}
<div class="table-wrap"><table>
  <thead><tr><th>Godot / GDScript</th><th>godot-blood</th><th>Reason</th></tr></thead>
  <tbody>
    <tr><td><code>String</code></td><td><a href="builtin/GString.html"><code>godot.GString</code></a></td><td>Avoids collision with Blood's <code>str</code> / string types</td></tr>
    <tr><td><code>Engine</code> (class)</td><td><a href="classes/EngineSingleton.html"><code>godot.EngineSingleton</code></a></td><td><code>godot.Engine</code> is the Blood effect bundle</td></tr>
    <tr><td><code>GDScript.new()</code></td><td><a href="classes/GDScript.html#method-new_instance"><code>GDScript.new_instance()</code></a></td><td><code>GDScript.new()</code> allocates the <code>GDScript</code> resource itself</td></tr>
    <tr><td><code>copy()</code> (class method)</td><td><code>copy_()</code></td><td>Reserved method name</td></tr>
    <tr><td>Blood keywords (<code>type</code>, <code>from</code>, <code>in</code>, ...)</td><td><code>r#type</code>, <code>r#from</code>, ...</td><td>Blood raw identifier syntax</td></tr>
    <tr><td><code>_ready</code>, <code>_process</code>, <code>_input</code></td><td><code>Node.on_ready</code>, <code>Node.on_process</code>, <code>Node.on_input</code></td><td>Typed, hash-checked virtual registration helpers</td></tr>
    <tr><td><code>null</code> (object argument)</td><td><a href="obj.html#const-null"><code>godot.NULL</code></a></td><td>Typed null marker implementing every <code>Is&lt;Class&gt;</code></td></tr>
    <tr><td><code>@export_range(...)</code></td><td><a href="register.html#fn-property-hinted"><code>class.property_hinted(...)</code></a></td><td>Explicit registration API (no proc-macros)</td></tr>
  </tbody>
</table></div>

{heading(2, "coming-from-gdext", "Coming from gdext")}
<p>If you already know Rust's <code>godot</code> (<code>gdext</code>) crate, this table maps every major concept and module directly to <code>godot-blood</code>:</p>
<div class="table-wrap"><table>
  <thead><tr><th>gdext (Rust)</th><th>godot-blood (Blood)</th><th>Notes</th></tr></thead>
  <tbody>
    <tr><td><code>#[gdextension]</code> + <code>ExtensionLibrary</code></td><td><code>@export("godot_blood_init")</code> + <a href="init.html#fn-run"><code>godot.run</code></a></td><td>Explicit class list inside the <code>run</code> closure; no link-time auto-discovery</td></tr>
    <tr><td><code>on_stage_init</code></td><td><a href="init.html#fn-startup"><code>library.startup</code></a></td><td>Runs once at Scene level after all classes register</td></tr>
    <tr><td><code>#[derive(GodotClass)]</code> + <code>#[class(base=Node2D)]</code></td><td><a href="init.html#fn-class"><code>library.class("MyNode", "Node2D", ...)</code></a></td><td>No proc-macros; Blood class extending Blood class is supported via <a href="instance.html#fn-with-parent"><code>with_parent</code></a></td></tr>
    <tr><td><code>#[func]</code> / <code>#[opt(default=...)]</code></td><td><a href="register.html#fn-method"><code>class.method0..10</code></a> + <a href="register.html#fn-defaults"><code>class.defaults</code></a></td><td>Place <code>defaults([...])</code> immediately before the method</td></tr>
    <tr><td><code>INode::ready</code>, <code>INode::process</code></td><td><a href="classes/Node.html#virtual-on_ready"><code>godot.Node.on_ready</code></a>, <a href="classes/Node.html#virtual-on_process"><code>godot.Node.on_process</code></a></td><td>1,390 generated typed helpers across 105 classes, hash-checked</td></tr>
    <tr><td><code>#[var]</code> / <code>#[export]</code> / <code>#[export_group]</code></td><td><a href="register.html#fn-property"><code>class.property</code></a>, <a href="register.html#fn-property-hinted"><code>property_hinted</code></a>, <a href="register.html#fn-property-group"><code>property_group</code></a></td><td>Always closure-based (no backing field required)</td></tr>
    <tr><td><code>#[signal]</code> + <code>TypedSignal::emit</code></td><td><a href="register.html#fn-signal"><code>class.signal</code></a> + <a href="instance.html#fn-emit"><code>godot.emit</code></a></td><td>Emission is untyped by name + <code>[godot.Arg]</code> slice</td></tr>
    <tr><td><code>Gd&lt;Node&gt;</code> (manual)</td><td><code>godot.Node</code> (<code>Copy</code> handle)</td><td>May be null or dangling; no per-call liveness check</td></tr>
    <tr><td><code>Gd&lt;Resource&gt;</code> (refcounted)</td><td><code>godot.Resource</code> (<code>linear struct</code>)</td><td>Explicit <code>.retain()</code> / <code>.release()</code>; compile error if leaked</td></tr>
    <tr><td><code>Base&lt;T&gt;</code> / <code>self.to_gd()</code></td><td><a href="instance.html#fn-this"><code>godot.this()</code></a></td><td>Returns current <code>Object</code> handle (store typed handle in <code>create</code>)</td></tr>
    <tr><td><code>self.base_mut()</code> / guard drop</td><td><a href="instance.html#fn-lend"><code>godot.lend(mut instance) {{ ... }}</code></a></td><td>Lends state back to box during re-entrant engine calls</td></tr>
    <tr><td><code>try_cast</code> / <code>upcast</code></td><td><code>.cast&lt;T&gt;() -&gt; Option&lt;T&gt;</code> / <code>.as_&lt;parent&gt;()</code></td><td><code>cast</code> to RefCounted returns an owned linear handle</td></tr>
    <tr><td><code>GodotConvert</code> / <code>ToGodot</code> / <code>FromGodot</code></td><td><a href="meta.html#trait-convert"><code>godot.Convert</code></a> + <a href="meta.html#enum-value"><code>godot.Value</code></a></td><td>Single trait; no <code>Result</code> conversion errors</td></tr>
    <tr><td><code>AsArg&lt;T&gt;</code></td><td><a href="meta.html#trait-argument"><code>Argument</code></a>, <a href="meta.html#trait-text"><code>Text</code></a>, <a href="obj.html#trait-handle"><code>Handle</code></a></td><td>Three focused traits for Variant, string, and object arguments</td></tr>
    <tr><td><code>task::spawn</code> / async signals</td><td>None</td><td>Use signals or <code>call_deferred</code></td></tr>
    <tr><td><code>godot_print!</code> / <code>godot_warn!</code></td><td><a href="global.html#fn-print"><code>godot.print</code></a>, <a href="global.html#fn-push_warning"><code>push_warning</code></a>, <a href="global.html#fn-push_error"><code>push_error</code></a></td><td>Standard Godot utility functions</td></tr>
  </tbody>
</table></div>
"""
    return {
        "file": "concepts.html",
        "title": "Concepts & Design — godot-blood",
        "heading": "Concepts & Design",
        "kind_prefix": "Guide",
        "lead": "Ownership, linear types, re-entrancy, naming rules, and how godot-blood compares to gdext.",
        "toc": toc,
        "body": body,
        "search": [
            ("M", "concepts", "type-categories"),
            ("M", "coming-from-gdext", "coming-from-gdext"),
        ],
    }


def build_init(type_links):
    pkg_snippet = """Package {
    name: "my_game"
    version: "0.1.0"
    deps: [
        Dep { name: "godot", source: .Path { path: "../godot" }, allow_ffi: true }
        Dep { name: "godot_classes", source: .Path { path: "../classes" }, allow_ffi: true }
    ]
    ffi: Ffi { symbols: ["godot_blood_init"] }
}"""

    toc = [
        ("package-setup", "package.blood setup"),
        ("bundle-engine", "Engine bundle"),
        ("fn-run", "run"),
        ("struct-library", "Library"),
        ("fn-key", "key"),
        ("reexecution-rules", "Registration rules"),
    ]

    body = f"""
{heading(2, "package-setup", "package.blood setup")}
<p>A Godot extension library written in Blood must export the fixed symbol <code>godot_blood_init</code> (called by <code>godot/glue/core.c</code>) and enable <code>allow_ffi: true</code> on both binding dependencies:</p>
{code_block(pkg_snippet, "blood")}
{callout("note", "Fixed initialization level", "<p>All Blood classes register at Godot's <code>SCENE</code> initialization level as runtime classes. Custom entry symbol names, <code>CORE</code>/<code>SERVERS</code>/<code>EDITOR</code> init levels, and <code>#[class(tool)]</code> are not currently supported. Check editor mode at runtime via <code>godot.EngineSingleton.singleton().is_editor_hint()</code>.</p>")}

{heading(2, "bundle-engine", "Engine bundle")}
{api_item(
    "bundle-engine-def",
    "pub bundle Engine = { Core, Interface, Builtin, Classes }",
    "<p>The Blood effect bundle required by every function that crosses into Godot. Add <code>needs { godot.Engine }</code> to your entry point, class describe functions, and any method that invokes Godot APIs. Individual services <code>Core</code>, <code>Interface</code>, and <code>Builtin</code> expose only private functions and cannot be called directly from game code.</p>",
    type_links=type_links,
)}

{heading(2, "fn-run", "run")}
{api_item(
    "fn-run-def",
    "pub fn run(get_proc_address: u64, handle: u64, initialization: u64, describe: (mut Library) -> ()) -> u8 needs { Engine }",
    "<p>Entry point called from your <code>@export(\"godot_blood_init\")</code> function. Initializes the GDExtension bridge, passes a mutable <a href=\"#struct-library\"><code>Library</code></a> handle to <code>describe</code>, and returns Godot's boolean status byte (<code>1</code> on success).</p>",
    type_links=type_links,
)}

{heading(2, "struct-library", "Library")}
{api_item(
    "struct-library-def",
    "pub struct Library",
    "<p>Handle passed into the <code>godot.run</code> closure for declaring Blood classes and startup hooks.</p>",
    type_links=type_links,
)}
{api_item(
    "fn-class",
    "pub fn Library.class<T: std.Storable>(mut library: Library, name: [u8], parent: [u8], create: () -> T, describe: (mut Class<T>) -> ()) needs { Engine }",
    "<p>Registers a Blood struct <code>T</code> as a Godot class named <code>name</code> inheriting from <code>parent</code> (either an engine class like <code>\"Node2D\"</code> or a previously registered Blood class). The <code>create</code> closure runs whenever Godot instantiates the class; <a href=\"instance.html#fn-this\"><code>godot.this()</code></a> is already valid inside <code>create</code>.</p>",
    type_links=type_links,
)}
{api_item(
    "fn-startup",
    "pub fn Library.startup(mut library: Library, body: () -> ()) needs { Engine }",
    "<p>Registers a closure that runs once during Scene-level initialization after all classes have been registered. Put one-time initialization or startup logging here rather than directly inside the <code>godot.run</code> body.</p>",
    type_links=type_links,
)}

{heading(2, "fn-key", "key")}
{api_item(
    "fn-key-def",
    "pub fn key<T: std.Storable>() -> std.hot.BoxKey<T>",
    "<p>Pure helper that creates a compile-time constant <code>BoxKey&lt;T&gt;</code> for fast instance dispatch. Store it in a <code>const</code> and pass it to <a href=\"register.html#fn-class-key\"><code>class.key(KEY)</code></a>. Without a key, each GDScript-to-Blood call incurs ~60 ns of extra dynamic lookup overhead.</p>",
    meta="pure",
    type_links=type_links,
)}

{heading(2, "reexecution-rules", "Registration rules")}
{callout("warn", "The describe closure runs on every event", "<p><code>godot.run</code> re-executes the <code>describe</code> closure to dispatch class creation, method calls, property access, virtual callbacks, and notifications by positional index:</p><ul><li>Never put side effects directly inside the <code>describe</code> closure — place them in <code>library.startup</code> or inside method bodies.</li><li>Never register classes, methods, properties, or signals conditionally (no <code>if</code> branches around registrations).</li><li>Always register a Blood parent class <em>before</em> any Blood subclass that inherits from it.</li><li>For large libraries, put each class's registration in its own helper function (<code>describe_player(mut library)</code>) to keep the entry point clean and fast to compile.</li></ul>")}
"""
    return {
        "file": "init.html",
        "title": "init — godot-blood",
        "heading": "init",
        "kind_prefix": "Module",
        "lead": "Extension entry point, Library registration, Engine effect bundle, and package.blood setup.",
        "toc": toc,
        "body": body,
        "search": [
            ("M", "init", "package-setup"),
            ("f", "run", "fn-run-def"),
            ("f", "key", "fn-key-def"),
            ("f", "Library.class", "fn-class"),
            ("f", "Library.startup", "fn-startup"),
        ],
    }


def build_register(type_links):
    toc = [
        ("struct-class", "Class<T> & key"),
        ("methods", "Methods, statics & defaults"),
        ("properties", "Properties, hints & groups"),
        ("virtuals", "Virtual callbacks, notification & to_string"),
        ("signals", "Signals"),
        ("constants-enums", "Constants & enums"),
    ]

    body = f"""
<p>All functions below are called inside a <a href="init.html#fn-class"><code>library.class(...)</code></a> closure. Generic parameters <code>A</code>, <code>V</code>, and <code>R</code> require <code>?Discard + godot.Convert</code>, and <code>T</code> requires <code>std.Storable</code>.</p>

{heading(2, "struct-class", "Class<T> & key")}
{api_item(
    "struct-class-def",
    "pub struct Class<T>",
    "<p>Builder handle passed to the <code>describe</code> closure of <code>Library.class</code>.</p>",
    type_links=type_links,
)}
{api_item(
    "fn-class-key",
    "pub fn Class.key<T: std.Storable>(mut class: Class<T>, key: std.hot.BoxKey<T>)",
    "<p>Attaches a constant <code>BoxKey&lt;T&gt;</code> created with <a href=\"init.html#fn-key-def\"><code>godot.key&lt;T&gt;()</code></a>. Optional, but recommended: eliminates ~60 ns per engine-to-Blood dispatch.</p>",
    meta="pure",
    type_links=type_links,
)}

{heading(2, "methods", "Methods, statics & defaults")}
{api_item(
    "fn-method",
    "pub fn Class.method0..10<T, A1..AN, R>(mut class: Class<T>, name: [u8], arg1..argN: [u8], body: (mut T, A1..AN) -> R) needs { Engine }",
    "<p>Registers an instance method taking 0 to 10 arguments (<code>method0</code>, <code>method1</code>, ..., <code>method10</code>). Godot receives the parameter names for Inspector/script introspection. Owning arguments (such as <code>GString</code> or <code>Variant</code>) are borrowed and automatically released after <code>body</code> returns; call <code>.retain()</code> to keep or return them.</p>",
    type_links=type_links,
)}
{api_item(
    "fn-static",
    "pub fn Class.static0..10<T, A1..AN, R>(mut class: Class<T>, name: [u8], arg1..argN: [u8], body: (A1..AN) -> R) needs { Engine }",
    "<p>Registers a static method taking 0 to 10 arguments (<code>static0</code> .. <code>static10</code>). Inside a static method, <code>godot.this()</code> is null.</p>",
    type_links=type_links,
)}
{api_item(
    "fn-defaults",
    "pub fn Class.defaults<T>(mut class: Class<T>, values: [Arg]) needs { Engine }",
    "<p>Supplies default values for the trailing parameters of the immediately following <code>methodN</code> or <code>staticN</code> registration. Build elements with <a href=\"meta.html#fn-arg\"><code>godot.arg(...)</code></a> (use explicit type suffixes like <code>10i64</code> or <code>2.0f64</code>).</p>"
    + code_block('class.defaults([godot.arg(2.0f64), godot.arg("km")])\nclass.method3("format_trip", "distance", "scale", "unit", Rover.format_trip)', "blood", type_links=type_links),
    type_links=type_links,
)}
{callout("warn", "Placement rules for Class.defaults", "<ul><li>Values fill the trailing parameters; extra values beyond the method's arity are dropped.</li><li>Calling <code>defaults</code> before a property, signal, or virtual silently discards those defaults.</li><li>Calling <code>defaults</code> before <code>property_group</code>, <code>property_subgroup</code>, <code>constant</code>, or <code>enum_value</code> carries them over to the next method. Always place <code>defaults</code> on the line directly above its target method.</li></ul>")}

{heading(2, "properties", "Properties, hints & groups")}
{api_item(
    "fn-property",
    "pub fn Class.property<T, V>(mut class: Class<T>, name: [u8], get: (T) -> V, set: (mut T, V) -> ()) needs { Engine }",
    "<p>Registers a read-write Godot property backed by getter and setter closures. No struct field with the same name is required. Also registers Godot methods <code>get_&lt;name&gt;</code> and <code>set_&lt;name&gt;</code> — do not register separate methods with those names.</p>",
    type_links=type_links,
)}
{api_item(
    "fn-read-only-property",
    "pub fn Class.read_only_property<T, V>(mut class: Class<T>, name: [u8], get: (T) -> V) needs { Engine }",
    "<p>Registers a read-only Godot property and its <code>get_&lt;name&gt;</code> method.</p>",
    type_links=type_links,
)}
{api_item(
    "fn-property-hinted",
    "pub fn Class.property_hinted<T, V>(mut class: Class<T>, name: [u8], hint: PropertyHint, hint_string: [u8], get: (T) -> V, set: (mut T, V) -> (), usage: PropertyUsageFlags = PROPERTY_USAGE_DEFAULT, class_name: [u8] = \"\") needs { Engine }",
    "<p>Registers a read-write property with an Inspector <a href=\"global.html#enum-PropertyHint\"><code>PropertyHint</code></a> (such as <code>PROPERTY_HINT_RANGE</code>, <code>PROPERTY_HINT_ENUM</code>, <code>PROPERTY_HINT_RESOURCE_TYPE</code>), hint string, optional <a href=\"global.html#enum-PropertyUsageFlags\"><code>PropertyUsageFlags</code></a>, and optional Godot class name.</p>",
    type_links=type_links,
)}
{api_item(
    "fn-read-only-property-hinted",
    "pub fn Class.read_only_property_hinted<T, V>(mut class: Class<T>, name: [u8], hint: PropertyHint, hint_string: [u8], get: (T) -> V, usage: PropertyUsageFlags = PROPERTY_USAGE_DEFAULT, class_name: [u8] = \"\") needs { Engine }",
    "<p>Read-only counterpart to <code>property_hinted</code>.</p>",
    type_links=type_links,
)}
{api_item(
    "fn-property-group",
    "pub fn Class.property_group<T>(mut class: Class<T>, name: [u8], prefix: [u8] = \"\") needs { Engine }",
    "<p>Adds an Inspector group heading for subsequent properties. Matches GDScript's <code>@export_group</code>.</p>",
    type_links=type_links,
)}
{api_item(
    "fn-property-subgroup",
    "pub fn Class.property_subgroup<T>(mut class: Class<T>, name: [u8], prefix: [u8] = \"\") needs { Engine }",
    "<p>Adds an Inspector subgroup heading for subsequent properties. Matches GDScript's <code>@export_subgroup</code>.</p>",
    type_links=type_links,
)}

{heading(2, "virtuals", "Virtual callbacks, notification & to_string")}
{callout("note", "Prefer generated Class.on_<virtual> helpers", "<p>105 engine classes provide 1,390 generated, typed, hash-checked virtual helpers such as <a href=\"classes/Node.html#virtual-on_ready\"><code>godot.Node.on_ready</code></a>, <a href=\"classes/Node.html#virtual-on_process\"><code>godot.Node.on_process</code></a>, and <a href=\"classes/Node.html#virtual-on_input\"><code>godot.Node.on_input</code></a>. They automatically retain/release <code>RefCounted</code> and owning builtin arguments and verify Godot's virtual method hash.</p>")}
{api_item(
    "fn-virtual",
    "pub fn Class.virtual0..10<T, A1..AN, R>(mut class: Class<T>, name: [u8], body: (mut T, A1..AN) -> R) needs { Engine }",
    "<p>Untyped fallback for overriding virtual callbacks by raw name (e.g. <code>\"_ready\"</code>) without hash verification. Prefer the generated <code>on_&lt;virtual&gt;</code> helper on the parent class whenever available.</p>",
    type_links=type_links,
)}
{api_item(
    "fn-notification",
    "pub fn Class.notification<T>(mut class: Class<T>, body: (mut T, i64) -> ()) needs { Engine }",
    "<p>Overrides Godot's <code>_notification(what)</code> hook. Receives the notification constant as <code>i64</code>. When a Blood class inherits another Blood class, parent notifications run first (or child first when Godot sends a reversed notification such as <code>NOTIFICATION_PREDELETE</code>).</p>",
    type_links=type_links,
)}
{api_item(
    "fn-to-string",
    "pub fn Class.to_string<T>(mut class: Class<T>, body: (T) -> str) needs { Engine }",
    "<p>Overrides Godot's <code>_to_string()</code> hook used by <code>str(obj)</code> and <code>print(obj)</code>.</p>",
    type_links=type_links,
)}

{heading(2, "signals", "Signals")}
{api_item(
    "fn-signal",
    "pub fn Class.signal<T>(mut class: Class<T>, name: [u8], describe: (mut SignalArguments) -> ()) needs { Engine }",
    "<p>Declares a Godot signal on the class. Describe typed parameters inside the closure using <code>signal.argument&lt;A&gt;(\"param_name\")</code>. Emit at runtime with <a href=\"instance.html#fn-emit\"><code>godot.emit</code></a>.</p>",
    type_links=type_links,
)}
{api_item(
    "fn-signal-argument",
    "pub fn SignalArguments.argument<A: ?Discard + Convert>(mut signal: SignalArguments, name: [u8]) needs { Engine }",
    "<p>Appends a typed parameter to the signal being declared.</p>",
    type_links=type_links,
)}

{heading(2, "constants-enums", "Constants & enums")}
{api_item(
    "fn-constant",
    "pub fn Class.constant<T>(mut class: Class<T>, name: [u8], value: i64) needs { Engine }",
    "<p>Registers an integer constant visible to GDScript and the Inspector as <code>ClassName.CONSTANT_NAME</code>.</p>",
    type_links=type_links,
)}
{api_item(
    "fn-enum-value",
    "pub fn Class.enum_value<T>(mut class: Class<T>, enum_name: [u8], name: [u8], value: i64) needs { Engine }",
    "<p>Registers a named integer constant grouped under a Godot enum <code>enum_name</code>. Bitfield registration is not currently built.</p>",
    type_links=type_links,
)}
"""
    return {
        "file": "register.html",
        "title": "register — godot-blood",
        "heading": "register",
        "kind_prefix": "Module",
        "lead": "Class<T> registration API: methods, defaults, properties with hints and groups, virtuals, signals, constants, and enums.",
        "toc": toc,
        "body": body,
        "search": [
            ("M", "register", "struct-class"),
            ("f", "Class.key", "fn-class-key"),
            ("f", "Class.method0", "fn-method"),
            ("f", "Class.static0", "fn-static"),
            ("f", "Class.defaults", "fn-defaults"),
            ("f", "Class.property", "fn-property"),
            ("f", "Class.read_only_property", "fn-read-only-property"),
            ("f", "Class.property_hinted", "fn-property-hinted"),
            ("f", "Class.read_only_property_hinted", "fn-read-only-property-hinted"),
            ("f", "Class.property_group", "fn-property-group"),
            ("f", "Class.property_subgroup", "fn-property-subgroup"),
            ("f", "Class.virtual0", "fn-virtual"),
            ("f", "Class.notification", "fn-notification"),
            ("f", "Class.to_string", "fn-to-string"),
            ("f", "Class.signal", "fn-signal"),
            ("f", "SignalArguments.argument", "fn-signal-argument"),
            ("f", "Class.constant", "fn-constant"),
            ("f", "Class.enum_value", "fn-enum-value"),
        ],
    }


def build_instance(type_links):
    toc = [
        ("fn-this", "this"),
        ("fn-lend", "lend"),
        ("fn-emit", "emit"),
        ("fn-with-parent", "with_parent"),
        ("rules", "Lifetime & thread rules"),
    ]

    parent_code = """fn Scout.boost(mut scout: Scout, extra: f64) needs { godot.Engine } {
    godot.with_parent<Rover, ()>() { mut parent =>
        parent.speed += extra
    }
}"""

    body = f"""
<p>Helper functions used inside Blood class constructors, methods, and virtual callbacks.</p>

{heading(2, "fn-this", "this")}
{api_item(
    "fn-this-def",
    "pub fn this() -> Object needs { Engine }",
    "<p>Returns the Godot <a href=\"classes/Object.html\"><code>Object</code></a> handle of the currently executing Blood instance. Valid inside the class <code>create</code> closure, instance methods, property accessors, notifications, <code>to_string</code>, and virtual callbacks. Returns a null <code>Object</code> inside static methods, inside <code>library.startup</code>, and after the current object has been freed during a <code>lend</code>.</p>",
    type_links=type_links,
)}

{heading(2, "fn-lend", "lend")}
{api_item(
    "fn-lend-def",
    "pub fn lend<T: std.Storable>(mut instance: T, body: () -> ()) needs { Engine }",
    "<p>Temporarily places <code>instance</code> back into its runtime box while <code>body</code> executes, then moves it back out when <code>body</code> returns. Wrap any Godot call that might synchronously call back into the same object (for example <code>add_child</code>, <code>call</code>, <code>set</code>, or freeing a node that triggers <code>_exit_tree</code>).</p>"
    "<p>If Godot destroys the object inside <code>body</code>, Blood state teardown is deferred until the outermost Blood call on this object returns.</p>",
    type_links=type_links,
)}

{heading(2, "fn-emit", "emit")}
{api_item(
    "fn-emit-def",
    "pub fn emit<T: std.Storable>(mut instance: T, name: [u8], args: [Arg]) needs { Engine }",
    "<p>Emits signal <code>name</code> on the current object with <code>args</code>. Automatically wraps the call in <code>godot.lend(mut instance)</code> so signal receivers connected back to the same Blood object can access it safely. Signal names and argument types are not statically checked, and Godot's returned <code>Error</code> code is discarded.</p>",
    type_links=type_links,
)}

{heading(2, "fn-with-parent", "with_parent")}
{api_item(
    "fn-with-parent-def",
    "pub fn with_parent<P: std.Storable, R: ?Discard>(body: (mut P) -> R) -> R needs { Engine }",
    "<p>Borrows the direct Blood parent struct <code>P</code> of a Blood subclass instance and passes <code>mut P</code> to <code>body</code>. Traps if the current class does not inherit directly from Blood struct <code>P</code>. If code inside <code>body</code> can call back into the child class, wrap <code>with_parent</code> inside <code>godot.lend</code>.</p>"
    + code_block(parent_code, "blood", type_links=type_links),
    type_links=type_links,
)}

{heading(2, "rules", "Lifetime & thread rules")}
{callout("danger", "Traps and threading", "<ul><li><strong>Single-thread affinity:</strong> A Blood instance can only be invoked on the thread that created it.</li><li><strong>After a trap:</strong> If a Blood method traps, that instance becomes permanently unavailable and any live Godot values owned in that stack frame leak.</li></ul>")}
"""
    return {
        "file": "instance.html",
        "title": "instance — godot-blood",
        "heading": "instance",
        "kind_prefix": "Module",
        "lead": "Runtime helpers inside Blood class methods: this, lend, emit, and with_parent.",
        "toc": toc,
        "body": body,
        "search": [
            ("M", "instance", "fn-this"),
            ("f", "this", "fn-this-def"),
            ("f", "lend", "fn-lend-def"),
            ("f", "emit", "fn-emit-def"),
            ("f", "with_parent", "fn-with-parent-def"),
        ],
    }


def build_obj(type_links):
    id_code = """let id = node.as_object().get_instance_id()
if godot.is_instance_id_valid(id) {
    let alive = godot.Object.from_instance_id(id)
    if let .Some(n) = alive.cast<godot.Node>() {
        godot.print(n.get_name())
    }
}"""

    toc = [
        ("struct-object", "Object"),
        ("liveness", "Checking if an object is alive"),
        ("const-null", "Null & NULL"),
        ("traits", "Handle, EngineObject & Is<Class>"),
        ("upcasting", "Upcasting with as_<parent>()"),
    ]

    body = f"""
<p>Core object handle types, null markers, and casting traits defined in <code>godot/object.blood</code>. For the 52 generated Godot methods on <code>Object</code> (<code>connect</code>, <code>call</code>, <code>get</code>, <code>set</code>, <code>get_instance_id</code>, etc.), see <a href="classes/Object.html"><code>classes/Object</code></a>.</p>

{heading(2, "struct-object", "Object")}
{api_item(
    "struct-object-def",
    "@derive(Copy, Eq)\npub struct Object",
    "<p>Untyped, non-owning handle to any Godot object. <code>Object</code> is <code>Copy</code> and does not increment or decrement reference counts even when pointing to a <code>RefCounted</code> instance. Use <a href=\"#fn-object-cast\"><code>cast&lt;T&gt;()</code></a> to obtain a typed handle (which acquires a reference when <code>T</code> is <code>RefCounted</code>).</p>",
    type_links=type_links,
)}
{api_item(
    "fn-object-from-pointer",
    "pub fn Object.from_pointer(pointer: u64) -> Object",
    "<p>Wraps a raw Godot object address as an <code>Object</code> handle without validation.</p>",
    meta="pure",
    type_links=type_links,
)}
{api_item(
    "fn-object-pointer",
    "pub fn Object.pointer(object: Object) -> u64",
    "<p>Returns the raw underlying pointer address (<code>0</code> when null).</p>",
    meta="pure",
    type_links=type_links,
)}
{api_item(
    "fn-object-is-null",
    "pub fn Object.is_null(object: Object) -> bool",
    "<p>Returns <code>true</code> when the underlying address is <code>0</code>. Does <strong>not</strong> check whether a non-zero manually managed object has been freed.</p>",
    meta="pure",
    type_links=type_links,
)}
{api_item(
    "fn-object-from-instance-id",
    "pub fn Object.from_instance_id(id: i64) -> Object needs { Engine }",
    "<p>Looks up a live Godot object by its 64-bit instance ID. Returns a null <code>Object</code> if the object has been freed or the ID is invalid.</p>",
    type_links=type_links,
)}
{api_item(
    "fn-object-cast",
    "pub fn Object.cast<T: ?Discard + EngineObject>(object: Object) -> Option<T> needs { Engine }",
    "<p>Safely checks Godot's runtime class hierarchy and casts <code>object</code> to <code>T</code>. Returns <code>.None</code> if <code>object</code> is null or not an instance of <code>T</code>. When <code>T</code> is a <code>RefCounted</code> subclass, the returned handle is an <strong>owned</strong> linear reference that you must release with <code>.release()</code>.</p>",
    type_links=type_links,
)}
{api_item(
    "fn-object-free",
    "pub fn Object.free(object: Object) needs { Engine }",
    "<p>Destroys a manually managed Godot object immediately. Calling <code>free()</code> on a <code>RefCounted</code> object logs a Godot error and does nothing.</p>",
    type_links=type_links,
)}

{heading(2, "liveness", "Checking if an object is alive")}
{callout("danger", "Do not call godot.is_instance_valid() on a freed handle", "<p>Passing a freed <code>Object</code> to <a href=\"global.html#fn-is_instance_valid\"><code>godot.is_instance_valid</code></a> constructs a Godot <code>Variant</code> from the raw pointer, which causes Godot 4.7.2 to read freed memory before checking validity. Instead, store the object's <code>i64</code> ID from <code>get_instance_id()</code> and check <a href=\"global.html#fn-is_instance_id_valid\"><code>godot.is_instance_id_valid(id)</code></a> or re-acquire via <code>Object.from_instance_id(id)</code>:</p>" + code_block(id_code, "blood", type_links=type_links))}

{heading(2, "const-null", "Null & NULL")}
{api_item(
    "const-null-def",
    "pub struct Null\npub const NULL: Null",
    "<p>Typed null object sentinel implementing <a href=\"#trait-handle\"><code>Handle</code></a> and every generated <code>Is&lt;Class&gt;</code> marker trait. Pass <code>godot.NULL</code> wherever an engine method expects an optional object parameter.</p>",
    type_links=type_links,
)}

{heading(2, "traits", "Handle, EngineObject & Is<Class>")}
{api_item(
    "trait-handle",
    "pub trait Handle {\n    fn object_address(value: Self) -> u64\n}",
    "<p>Implemented by <code>Object</code>, <code>Null</code>, and all 1,068 generated engine class structs.</p>",
    type_links=type_links,
)}
{api_item(
    "trait-engine-object",
    "pub trait EngineObject {\n    fn class_slot() -> u32\n    fn class_name() -> str\n    fn is_counted() -> bool\n    fn from_address(address: u64) -> Self\n}",
    "<p>Metadata trait implemented by every generated engine class to power <code>Object.cast&lt;T&gt;()</code> and typed virtual marshalling.</p>",
    type_links=type_links,
)}

{heading(2, "upcasting", "Upcasting with as_<parent>()")}
<p>Every generated engine class provides <code>as_&lt;ancestor&gt;()</code> for each ancestor class in its hierarchy (for example <code>sprite.as_node2d()</code>, <code>sprite.as_canvas_item()</code>, <code>sprite.as_node()</code>, <code>sprite.as_object()</code>). Manually managed classes return a copied handle; <code>RefCounted</code> classes return a borrowed <code>view godot.&lt;Parent&gt;</code> (except <code>as_object()</code>, which returns a non-owning <code>godot.Object</code>).</p>
"""
    return {
        "file": "obj.html",
        "title": "obj — godot-blood",
        "heading": "obj",
        "kind_prefix": "Module",
        "lead": "Object handles, casting, lifetime checks, Null, Handle, EngineObject, and inheritance upcasts.",
        "toc": toc,
        "body": body,
        "search": [
            ("M", "obj", "struct-object"),
            ("f", "Object.from_pointer", "fn-object-from-pointer"),
            ("f", "Object.pointer", "fn-object-pointer"),
            ("f", "Object.is_null", "fn-object-is-null"),
            ("f", "Object.from_instance_id", "fn-object-from-instance-id"),
            ("f", "Object.cast", "fn-object-cast"),
            ("f", "Object.free", "fn-object-free"),
            ("k", "NULL", "const-null-def"),
        ],
    }


def build_meta(type_links):
    toc = [
        ("traits", "Value, Convert, Argument & Text"),
        ("args", "Nil, Arg & arg()"),
        ("variant", "Variant conversions"),
        ("strings", "GString & StringName helpers"),
        ("packed", "Bulk PackedVector2Array helpers"),
        ("supported-types", "Supported & unsupported types"),
    ]

    body = f"""
<p>Conversion traits, dynamic <code>Variant</code> helpers, text conversions, and bulk packed-array helpers from <code>godot/value.blood</code> and <code>godot/packed.blood</code>.</p>

{heading(2, "traits", "Value, Convert, Argument & Text")}
{api_item(
    "enum-value",
    "pub enum Value {\n    Words([u64; 8]),\n    Text(str),\n}",
    "<p>Intermediate ABI representation used by <a href=\"#trait-convert\"><code>Convert</code></a> and <a href=\"#trait-argument\"><code>Argument</code></a>.</p>",
    type_links=type_links,
)}
{api_item(
    "trait-convert",
    "pub trait Convert {\n    fn kind() -> u32\n    fn is_text() -> bool { false }\n    fn from_value(move value: Value) -> Self\n    fn into_value(move value: Self) -> Value\n}",
    "<p>Bidirectional conversion between Blood types and Godot Variants for registered method parameters, return values, properties, signals, and <code>Variant.from/to/into</code>.</p>",
    type_links=type_links,
)}
{api_item(
    "trait-argument",
    "pub trait Argument {\n    fn argument_kind() -> u32\n    fn argument_value(value: Self) -> Value\n}",
    "<p>Borrowing conversion for passing values into Godot methods taking a <code>Variant</code> parameter, variadic functions, <code>godot.emit</code>, or <code>godot.arg()</code> without consuming the caller's value.</p>",
    type_links=type_links,
)}
{api_item(
    "trait-text",
    "pub trait Text {\n    fn text_kind() -> u32\n    fn text_value(value: Self) -> Value\n}",
    "<p>Implemented by <code>str</code>, <a href=\"builtin/GString.html\"><code>GString</code></a>, <a href=\"builtin/StringName.html\"><code>StringName</code></a>, and <a href=\"builtin/NodePath.html\"><code>NodePath</code></a> so string-accepting Godot APIs accept Blood string literals directly.</p>",
    type_links=type_links,
)}

{heading(2, "args", "Nil, Arg & arg()")}
{api_item(
    "struct-nil",
    "pub struct Nil",
    "<p>Represents Godot's <code>null</code> Variant value.</p>",
    type_links=type_links,
)}
{api_item(
    "fn-arg",
    "pub struct Arg\npub fn arg<T: ?Discard + Argument>(value: T) -> Arg",
    "<p>Packs any <code>Argument</code> value into an untyped <code>Arg</code> slice element for <code>godot.emit</code>, <code>class.defaults</code>, and <code>*_with</code> variadic functions.</p>",
    meta="pure",
    type_links=type_links,
)}

{heading(2, "variant", "Variant conversions")}
{api_item(
    "fn-variant-from",
    "pub fn Variant.from<T: ?Discard + Convert>(move value: T) -> Variant needs { Engine }",
    "<p>Moves a Blood value into a new linear <a href=\"builtin/Variant.html\"><code>Variant</code></a>. You must release the returned <code>Variant</code> with <code>.release()</code>.</p>",
    type_links=type_links,
)}
{api_item(
    "fn-variant-to",
    "pub fn Variant.to<T: ?Discard + Convert>(variant: Variant) -> T needs { Engine }",
    "<p>Reads a typed value out of a borrowed <code>Variant</code>. Does not report type mismatches; reading a non-object Variant as <code>Object</code> returns a null <code>Object</code>.</p>",
    type_links=type_links,
)}
{api_item(
    "fn-variant-into",
    "pub fn Variant.into<T: ?Discard + Convert>(move variant: Variant) -> T needs { Engine }",
    "<p>Extracts a typed value and releases <code>variant</code> in one step.</p>",
    type_links=type_links,
)}
{api_item(
    "fn-variant-type-code",
    "pub fn Variant.type_code(variant: Variant) -> u32 needs { Engine }",
    "<p>Returns Godot's runtime <a href=\"global.html#enum-Variant.Type\"><code>Variant.Type</code></a> integer tag.</p>",
    type_links=type_links,
)}
{callout("warn", "RefCounted lifetime with Variant.to<Object> / Variant.into<Object>", "<p><code>Variant.to&lt;Object&gt;()</code> returns a non-owning <code>Object</code> handle. Calling <code>Variant.into&lt;Object&gt;()</code> releases the <code>Variant</code> immediately — if that <code>Variant</code> held the last reference to a <code>RefCounted</code> object, the returned <code>Object</code> dangles. Instead, call <code>v.to&lt;godot.Object&gt;().cast&lt;T&gt;()</code> first to acquire an owned reference, and only then release <code>v</code>.</p>")}

{heading(2, "strings", "GString & StringName helpers")}
{api_item(
    "fn-gstring-from-str",
    "pub fn GString.from_str(text: str) -> GString needs { Engine }",
    "<p>Allocates a linear Godot <code>GString</code> from a UTF-8 Blood <code>str</code>.</p>",
    type_links=type_links,
)}
{api_item(
    "fn-gstring-to-str",
    "pub fn GString.to_str(value: GString) -> str needs { Engine }",
    "<p>Copies a borrowed <code>GString</code> into a Blood <code>str</code> without releasing <code>value</code>.</p>",
    type_links=type_links,
)}
{api_item(
    "fn-gstring-into-str",
    "pub fn GString.into_str(move value: GString) -> str needs { Engine }",
    "<p>Converts a <code>GString</code> into a Blood <code>str</code> and releases the <code>GString</code>.</p>",
    type_links=type_links,
)}
{api_item(
    "fn-stringname-from-str",
    "pub fn StringName.from_str(text: str) -> StringName needs { Engine }",
    "<p>Creates a linear Godot <a href=\"builtin/StringName.html\"><code>StringName</code></a> from a Blood <code>str</code>.</p>",
    type_links=type_links,
)}

{heading(2, "packed", "Bulk PackedVector2Array helpers")}
{api_item(
    "fn-packed-v2-from-slice",
    "pub fn PackedVector2Array.from_slice(values: [Vector2]) -> PackedVector2Array needs { Engine }",
    "<p>Copies an entire Blood <code>[Vector2]</code> slice into a new linear <a href=\"builtin/PackedVector2Array.html\"><code>PackedVector2Array</code></a> in a single C memcpy — ideal for bulk per-frame geometry or position updates.</p>",
    type_links=type_links,
)}
{api_item(
    "fn-packed-v2-to-vec",
    "pub fn PackedVector2Array.to_vec(packed: PackedVector2Array) -> Vec<Vector2> needs { Engine }",
    "<p>Copies a borrowed <code>PackedVector2Array</code> into a Blood <code>Vec&lt;Vector2&gt;</code> in one bulk copy.</p>",
    type_links=type_links,
)}

{heading(2, "supported-types", "Supported & unsupported types")}
<ul>
  <li><strong>Implements <code>Convert</code>:</strong> <code>()</code>, <code>Nil</code>, <code>bool</code>, <code>i64</code>, <code>f64</code>, <code>str</code>, <code>Object</code>, and all 35 builtin storage types in <code>godot/types.blood</code> (including <code>Variant</code>).</li>
  <li><strong>Implements <code>Argument</code>:</strong> The same set excluding <code>()</code>.</li>
  <li><strong>Not implemented:</strong> Engine class handles (<code>Node</code>, <code>Resource</code>, etc.) do <em>not</em> implement <code>Convert</code> or <code>Argument</code> directly — accept <code>godot.Object</code> in registered methods and pass <code>godot.arg(node.as_object())</code> to untyped calls. Narrow numeric types (<code>i32</code>, <code>f32</code>), <code>Option&lt;T&gt;</code>, and <code>Vec&lt;T&gt;</code> also have no <code>Convert</code> impl; write explicit suffixes like <code>10i64</code> or <code>1.0f64</code>.</li>
</ul>
"""
    return {
        "file": "meta.html",
        "title": "meta — godot-blood",
        "heading": "meta",
        "kind_prefix": "Module",
        "lead": "Value, Convert, Argument, Text, Variant conversions, string helpers, and bulk packed arrays.",
        "toc": toc,
        "body": body,
        "search": [
            ("M", "meta", "traits"),
            ("f", "arg", "fn-arg"),
            ("f", "Variant.from", "fn-variant-from"),
            ("f", "Variant.to", "fn-variant-to"),
            ("f", "Variant.into", "fn-variant-into"),
            ("f", "Variant.type_code", "fn-variant-type-code"),
            ("f", "GString.from_str", "fn-gstring-from-str"),
            ("f", "GString.to_str", "fn-gstring-to-str"),
            ("f", "GString.into_str", "fn-gstring-into-str"),
            ("f", "StringName.from_str", "fn-stringname-from-str"),
            ("f", "PackedVector2Array.from_slice", "fn-packed-v2-from-slice"),
            ("f", "PackedVector2Array.to_vec", "fn-packed-v2-to-vec"),
        ],
    }


def build_internals(type_links):
    toc = [
        ("virtual-call", "VirtualCall & Class.bind_virtual"),
        ("passed", "Passed & call_variadic"),
        ("classes-service", "Classes extern service"),
        ("lookup", "Lookup functions"),
        ("raw-words", "raw_words & from_raw_words"),
    ]

    body = f"""
{callout("danger", "Not for game code", "<p>Everything on this page is public solely because the generated <code>godot_classes</code> package calls into <code>godot</code> across package boundaries. Signatures and invariants may change without notice, and misuse can cause memory corruption or double frees.</p>")}

{heading(2, "virtual-call", "VirtualCall & Class.bind_virtual")}
{api_item(
    "internal-virtual-call",
    "pub struct VirtualCall\npub fn Class.bind_virtual<T: std.Storable>(mut class: Class<T>, name: [u8], hash: u32, return_kind: u32, return_is_ref: u8, body: (mut T, VirtualCall) -> ()) needs { Engine }\npub fn VirtualCall.read<A>(call: VirtualCall, index: u64) -> A\npub fn VirtualCall.read_ref<T>(call: VirtualCall, index: u64) -> T\npub fn VirtualCall.read_object<T>(call: VirtualCall, index: u64) -> T\npub fn VirtualCall.write<R>(call: VirtualCall, move value: R)\npub fn VirtualCall.write_ref<T>(call: VirtualCall, value: T)\npub fn VirtualCall.write_object<T>(call: VirtualCall, value: T)\npub fn VirtualCall.drop<A>(move value: A)",
    "<p>Low-level marshalling frame used by the 1,390 generated <code>Class.on_&lt;virtual&gt;</code> helpers. <code>read_ref</code> returns an owned linear <code>RefCounted</code> handle that must be released.</p>",
    type_links=type_links,
)}

{heading(2, "passed", "Passed & call_variadic")}
{api_item(
    "internal-passed",
    "pub linear struct Passed\npub fn call_variadic(slot: u32, class_name: str, name: str, hash: i64, object: u64, first: [Arg], rest: [Arg]) -> Variant needs { Engine }",
    "<p>Argument staging buffer (<code>Passed.text</code>, <code>variant</code>, <code>empty</code>, <code>word</code>, <code>drop</code>) and vararg engine dispatch helper generated for variadic class methods.</p>",
    type_links=type_links,
)}

{heading(2, "classes-service", "Classes extern service")}
{api_item(
    "internal-classes",
    "pub extern service Classes",
    "<p>C glue bridge exposing <code>call</code>, <code>call_static</code>, <code>create</code>, <code>singleton</code>, <code>retain</code>, and <code>release</code> to generated class files.</p>",
    type_links=type_links,
)}

{heading(2, "lookup", "Lookup functions")}
{api_item(
    "internal-lookup",
    "pub fn find_type(name: [u8]) -> u32\npub fn find_utility_function(name: [u8], hash: i64) -> u64\npub fn find_builtin_method(type_code: u32, name: [u8], hash: i64) -> u64\npub fn find_constructor(type_code: u32, index: i32) -> u64\npub fn find_destructor(type_code: u32) -> u64\npub fn find_operator(op: u32, left: u32, right: u32) -> u64\npub fn find_class_method(class_name: [u8], method_name: [u8], hash: i64) -> u64",
    "<p>Raw GDExtension proc-address lookup helpers from <code>godot/lookup.blood</code>.</p>",
    type_links=type_links,
)}

{heading(2, "raw-words", "raw_words & from_raw_words")}
{api_item(
    "internal-raw-words",
    "pub fn <Type>.raw_words(value: <Type>) -> [u64; N]\npub fn <Type>.from_raw_words(words: [u64; N]) -> <Type>",
    "<p>35 generated raw-word conversion pairs in <code>godot/raw.blood</code> used to move values across the C glue boundary. Calling <code>raw_words</code> followed by <code>from_raw_words</code> on a <code>linear</code> type creates a second owner without incrementing any reference count and will cause a <strong>double free</strong>.</p>",
    type_links=type_links,
)}
"""
    return {
        "file": "internals.html",
        "title": "internals — godot-blood",
        "heading": "internals",
        "kind_prefix": "Module",
        "lead": "Internal binding primitives public only for generated code. Do not use from game code.",
        "toc": toc,
        "body": body,
        "search": [
            ("M", "internals", "virtual-call"),
            ("f", "Class.bind_virtual", "internal-virtual-call"),
            ("f", "call_variadic", "internal-passed"),
        ],
    }
