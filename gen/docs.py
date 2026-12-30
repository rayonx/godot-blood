import html
import json
import re
import shutil
import sys
import time
from pathlib import Path

GEN_DIR = Path(__file__).resolve().parent
ROOT = GEN_DIR.parent
OUT = ROOT / "docs"
ASSETS = GEN_DIR / "docs"

sys.path.insert(0, str(GEN_DIR))

import api as model
import builtin as builtin_gen
import classes as classes_gen
import values as values_mod
from docs import guide
from docs.bbcode import Resolver, code_block, godot_class_url, highlight_blood, render_bbcode, slug

HREF_RE = re.compile(r'href="([^"]+)"')
ID_RE = re.compile(r'\bid="([^"]+)"')
STRAY_BBCODE_RE = re.compile(r'(?<!#)\[(method|member|signal|constant|enum|param|codeblock|codeblocks|gdscript|csharp)\b')

OPERATOR_SYMBOLS = {
    "equal": "==",
    "not_equal": "!=",
    "less": "<",
    "less_equal": "<=",
    "greater": ">",
    "greater_equal": ">=",
    "add": "+",
    "subtract": "-",
    "multiply": "*",
    "divide": "/",
    "negate": "unary -",
    "positive": "unary +",
    "module": "%",
    "power": "**",
    "shift_left": "<<",
    "shift_right": ">>",
    "bit_and": "&",
    "bit_or": "|",
    "bit_xor": "^",
    "bit_negate": "~",
    "and": "and",
    "or": "or",
    "xor": "xor",
    "not": "not",
    "in": "in",
}

GUIDE_MODULES = [
    ("index.html", "Overview"),
    ("concepts.html", "Concepts & Design"),
]

FRAMEWORK_MODULES = [
    ("init.html", "init"),
    ("register.html", "register"),
    ("instance.html", "instance"),
    ("obj.html", "obj"),
    ("meta.html", "meta"),
    ("internals.html", "internals"),
]

CORE_MODULES = GUIDE_MODULES + FRAMEWORK_MODULES

API_MODULES = [
    ("classes/index.html", "classes"),
    ("builtin/index.html", "builtin"),
    ("global.html", "global"),
    ("all.html", "All Items"),
]

TOP_NAV = [
    ("index.html", "Guide", {"index.html", "concepts.html", "init.html", "register.html", "instance.html", "obj.html", "meta.html", "internals.html"}),
    ("classes/index.html", "Classes", {"classes/index.html"}),
    ("builtin/index.html", "Builtins", {"builtin/index.html"}),
    ("global.html", "Global", {"global.html"}),
    ("all.html", "All", {"all.html"}),
]

SEARCH_ICON = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>'
MENU_ICON = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="4" x2="20" y1="6" y2="6"/><line x1="4" x2="20" y1="12" y2="12"/><line x1="4" x2="20" y1="18" y2="18"/></svg>'
GITHUB_URL = "https://github.com/rayonx/godot-blood"


def first_signature(text):
    line = text.splitlines()[0].strip()
    if line.endswith(" {"):
        return line[:-2]
    return line


def parse_type_structs():
    text = (ROOT / "godot" / "types.blood").read_text(encoding="utf-8")
    structs = {}
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        start = i
        if line.startswith("@derive(") and i + 1 < len(lines) and lines[i + 1].startswith("pub "):
            i += 1
            line = lines[i]
        m = re.match(r'^pub (?:linear )?struct ([A-Za-z0-9_]+)', line)
        if m:
            name = m.group(1)
            block = [lines[start]] if start != i else []
            block.append(line)
            if "{" in line and "}" not in line:
                i += 1
                while i < len(lines):
                    block.append(lines[i])
                    if lines[i].strip() == "}":
                        break
                    i += 1
            structs[name] = "\n".join(block)
        i += 1
    return structs


def builtin_blood_name(b_name):
    if b_name == "String":
        return "GString"
    return b_name


def render_shell(
    *,
    title,
    heading,
    kind_prefix,
    lead,
    body,
    toc,
    active_nav,
    depth,
    breadcrumbs=None,
    badges=None,
    ext_url=None,
    ext_label="Godot 4.7 docs",
    extra_sidebar=None,
    show_godot_badge=False,
):
    prefix = "../" * depth

    def nav_items(items):
        out = []
        for path, label in items:
            cls = "nav-link active" if active_nav == path else "nav-link"
            out.append(f'<a class="{cls}" href="{prefix}{path}">{html.escape(label)}</a>')
        return "".join(out)

    top_nav_html = "".join(
        f'<a class="{"active" if active_nav in group else ""}" href="{prefix}{path}">{html.escape(label)}</a>'
        for path, label, group in TOP_NAV
    )

    extra_html = ""
    if extra_sidebar:
        heading_text, links = extra_sidebar
        items = "".join(
            f'<a class="nav-link" href="{prefix}{href}">{html.escape(label)}</a>'
            for href, label in links
        )
        extra_html = f'<div class="sidebar-group"><div class="sidebar-heading">{html.escape(heading_text)}</div>{items}</div>'

    toc_rail_html = ""
    shell_cls = "shell"
    if toc:
        toc_links = "".join(f'<a href="#{anc}">{html.escape(label)}</a>' for anc, label in toc)
        toc_rail_html = (
            '<aside class="toc-rail">'
            '<div class="toc-title">On This Page</div>'
            f'<nav class="toc-list">{toc_links}</nav>'
            '</aside>'
        )
    else:
        shell_cls = "shell no-toc"

    crumb_html = ""
    if breadcrumbs:
        parts = []
        for idx, (label, href) in enumerate(breadcrumbs):
            if idx > 0:
                parts.append("<span>/</span>")
            if href is not None:
                parts.append(f'<a href="{prefix}{href}">{html.escape(label)}</a>')
            else:
                parts.append(f'<span class="crumb-cur">{html.escape(label)}</span>')
        crumb_html = f'<nav class="breadcrumbs" aria-label="Breadcrumb">{"".join(parts)}</nav>'

    badge_html = ""
    if badges:
        spans = "".join(f'<span class="badge badge-{cls}">{html.escape(text)}</span>' for cls, text in badges)
        badge_html = f'<div class="badges">{spans}</div>'

    ext_html = ""
    if ext_url:
        ext_html = f'<a class="ext-link" href="{html.escape(ext_url, quote=True)}" target="_blank" rel="noopener">{html.escape(ext_label)} &nearr;</a>'
    elif show_godot_badge:
        ext_html = (
            '<a class="godot-badge" href="https://godotengine.org/" target="_blank" rel="noopener" title="Made for Godot Engine">'
            '<span class="godot-badge-label">Made for</span>'
            f'<img class="godot-logo godot-logo-dark" src="{prefix}godot-logo-dark.svg" alt="Godot Engine">'
            f'<img class="godot-logo godot-logo-light" src="{prefix}godot-logo-light.svg" alt="Godot Engine">'
            '</a>'
        )

    kind_span = f'<span class="kind-prefix">{html.escape(kind_prefix)} </span>' if kind_prefix else ""
    lead_html = f'<p class="lead">{lead}</p>' if lead else ""

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<link rel="stylesheet" href="{prefix}site.css">
</head>
<body data-root="{prefix}">
<header class="site-header">
  <div class="header-inner">
    <button class="menu-btn" id="menu-btn" type="button" aria-label="Toggle navigation">{MENU_ICON}</button>
    <a class="brand" href="{prefix}index.html">
      <span class="brand-mark">GB</span>
      <span>godot-blood</span>
      <span class="brand-ver">Godot 4.7.2</span>
    </a>
    <nav class="top-nav" aria-label="Primary">{top_nav_html}</nav>
    <div class="header-actions">
      <button class="cmd-trigger" id="cmd-trigger" type="button" aria-label="Search documentation">
        <span class="cmd-trigger-left">{SEARCH_ICON}<span>Search documentation...</span></span>
        <kbd>&#8984;K</kbd>
      </button>
      <a class="btn-ghost" href="{GITHUB_URL}" target="_blank" rel="noopener">GitHub</a>
      <select class="theme-select" id="theme-select" aria-label="Color theme">
        <option value="dark" selected>Dark</option>
        <option value="light">Light</option>
        <option value="system">System</option>
      </select>
      <button class="btn-ghost" id="help-btn" type="button" title="Keyboard shortcuts">?</button>
    </div>
  </div>
</header>
<div class="{shell_cls}">
  <aside class="sidebar" id="sidebar">
    <div class="sidebar-group">
      <div class="sidebar-heading">Getting Started</div>
      {nav_items(GUIDE_MODULES)}
    </div>
    <div class="sidebar-group">
      <div class="sidebar-heading">Framework</div>
      {nav_items(FRAMEWORK_MODULES)}
    </div>
    <div class="sidebar-group">
      <div class="sidebar-heading">Godot API</div>
      {nav_items(API_MODULES)}
    </div>
    {extra_html}
  </aside>
  <main class="main-col">
    {crumb_html}
    <div class="page-header">
      <div class="page-header-row">
        <div>
          <h1>{kind_span}{html.escape(heading)}</h1>
          {badge_html}
        </div>
        {ext_html}
      </div>
      {lead_html}
    </div>
    {body}
    <footer class="footer">
      <div class="footer-row">
        <span>godot-blood &middot; Made for Godot Engine 4.7.2 &middot; Blood 0.0.28</span>
        <a class="footer-godot" href="https://godotengine.org/" target="_blank" rel="noopener" title="Godot Engine">
          <span>Made for</span>
          <img class="godot-logo godot-logo-dark" src="{prefix}godot-logo-dark.svg" alt="Godot Engine">
          <img class="godot-logo godot-logo-light" src="{prefix}godot-logo-light.svg" alt="Godot Engine">
        </a>
      </div>
      <div class="footer-legal">
        godot-blood is not affiliated with or endorsed by the Godot Foundation. godot-blood uses the GODOT&reg; name and logos under a permissive license granted by the <a href="https://godot.foundation/policies-and-procedures/trademark-policy" target="_blank" rel="noopener">Godot Foundation</a>. Godot Engine logo &copy; 2017 Andrea Calabr&oacute; (<a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a>). API descriptions &copy; Godot Engine contributors (MIT).
      </div>
    </footer>
  </main>
  {toc_rail_html}
</div>
<div class="modal-backdrop" id="cmd-modal" role="dialog" aria-modal="true" aria-label="Search documentation">
  <div class="cmd-dialog">
    <div class="cmd-input-row">
      {SEARCH_ICON}
      <input class="cmd-input" id="cmd-input" type="search" placeholder="Search classes, builtins, methods, virtuals, GDScript names..." autocomplete="off" spellcheck="false">
      <kbd>Esc</kbd>
    </div>
    <div class="cmd-tabs">
      <button class="cmd-tab active" data-kind="all" type="button">All</button>
      <button class="cmd-tab" data-kind="class" type="button">Classes</button>
      <button class="cmd-tab" data-kind="builtin" type="button">Builtins</button>
      <button class="cmd-tab" data-kind="method" type="button">Methods</button>
      <button class="cmd-tab" data-kind="virtual" type="button">Virtuals</button>
      <button class="cmd-tab" data-kind="prop" type="button">Properties</button>
      <button class="cmd-tab" data-kind="signal" type="button">Signals</button>
      <button class="cmd-tab" data-kind="enum" type="button">Enums</button>
    </div>
    <div class="cmd-list" id="cmd-list"></div>
    <div class="cmd-foot">
      <span id="cmd-count">0 results</span>
      <span><kbd>&uarr;</kbd> <kbd>&darr;</kbd> navigate &middot; <kbd>Enter</kbd> open &middot; prefix <code>class:</code> <code>virtual:</code> <code>fn:</code></span>
    </div>
  </div>
</div>
<div class="modal-backdrop" id="help-modal" role="dialog" aria-modal="true" aria-label="Keyboard shortcuts">
  <div class="help-dialog">
    <button class="modal-close" id="help-close" type="button" aria-label="Close">&times;</button>
    <h3>Keyboard Shortcuts</h3>
    <div class="table-wrap">
      <table>
        <tbody>
          <tr><td><kbd>&#8984;K</kbd> / <kbd>Ctrl+K</kbd></td><td>Open command palette</td></tr>
          <tr><td><kbd>S</kbd> or <kbd>/</kbd></td><td>Open command palette</td></tr>
          <tr><td><kbd>&uarr;</kbd> / <kbd>&darr;</kbd></td><td>Move through search results</td></tr>
          <tr><td><kbd>Enter</kbd></td><td>Open selected search result</td></tr>
          <tr><td><kbd>Esc</kbd></td><td>Close dialogs or mobile menu</td></tr>
          <tr><td><kbd>?</kbd></td><td>Show this dialog</td></tr>
        </tbody>
      </table>
    </div>
    <p><strong>Query filters:</strong> use the filter tabs or prefix with <code>class:</code>, <code>builtin:</code>, <code>fn:</code>, <code>method:</code>, <code>virtual:</code>, <code>prop:</code>, <code>signal:</code>, <code>enum:</code>, <code>const:</code>, <code>op:</code>, or <code>ctor:</code>. GDScript names like <code>String</code>, <code>Engine</code>, and <code>_ready</code> also resolve.</p>
  </div>
</div>
<script src="{prefix}index.js"></script>
<script src="{prefix}site.js"></script>
</body>
</html>
"""

def write_file(rel_path, content):
    target = OUT / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def build_all():
    t0 = time.monotonic()
    api = model.load()
    bg = builtin_gen.Generator(api)
    bg.files()
    cg = classes_gen.Generator(api)
    inherited_set = set(classes_gen.read_inherited(cg))
    type_structs = parse_type_structs()

    class_by_name = {c.name: c for c in api.classes}
    builtin_by_name = {b.name: b for b in api.builtins}
    subclasses = {c.name: [] for c in api.classes}
    for c in api.classes:
        if c.inherits and c.inherits in subclasses:
            subclasses[c.inherits].append(c.name)
    for k in subclasses:
        subclasses[k].sort(key=lambda n: cg.name_of(n).lower())

    class_blood_names = {c.name: cg.name_of(c.name) for c in api.classes}
    builtin_blood_names = {b.name: builtin_blood_name(b.name) for b in api.builtins}
    class_pages = {c.name: f"classes/{class_blood_names[c.name]}.html" for c in api.classes}
    builtin_pages = {b.name: f"builtin/{builtin_blood_names[b.name]}.html" for b in api.builtins}
    builtin_pages["Variant"] = "builtin/Variant.html"
    builtin_blood_names["Variant"] = "Variant"
    class_parents = {c.name: c.inherits for c in api.classes}

    type_links = {}
    for gname, bname in class_blood_names.items():
        type_links[bname] = class_pages[gname]
    for gname, bname in builtin_blood_names.items():
        type_links[bname] = builtin_pages[gname]
    for ge in api.global_enums:
        if "." not in ge.name:
            type_links[ge.name] = f"global.html#enum-{slug(ge.name)}"
    type_links["Library"] = "init.html#struct-library"
    type_links["Class"] = "register.html#struct-class"
    type_links["Engine"] = "init.html#bundle-engine"
    type_links["SignalArguments"] = "register.html#fn-signal-argument"
    type_links["Null"] = "obj.html#const-null"
    type_links["Handle"] = "obj.html#trait-handle"
    type_links["EngineObject"] = "obj.html#trait-engine-object"
    type_links["Value"] = "meta.html#enum-value"
    type_links["Convert"] = "meta.html#trait-convert"
    type_links["Argument"] = "meta.html#trait-argument"
    type_links["Text"] = "meta.html#trait-text"
    type_links["Arg"] = "meta.html#fn-arg"
    type_links["VirtualCall"] = "internals.html#internal-virtual-call"
    type_links["Passed"] = "internals.html#internal-passed"

    anchors = {}

    def add_anchor(page, anc):
        anchors.setdefault(page, set()).add(anc)

    global_page = "global.html"
    anchors[global_page] = {"utilities", "enums", "constants"}
    for u in api.utilities:
        add_anchor(global_page, f"fn-{slug(u.name)}")
        if f"u.{u.name}.with" in bg.entries:
            add_anchor(global_page, f"fn-{slug(u.name)}_with")
    for e in api.global_enums:
        add_anchor(global_page, f"enum-{slug(e.name)}")
        for vname in e.values:
            add_anchor(global_page, f"enumval-{slug(vname)}")
    for cname in api.global_constants:
        add_anchor(global_page, f"const-{slug(cname)}")

    anchors["builtin/Variant.html"] = {"overview", "methods", "conversions", "enums"}
    for b in api.builtins:
        p = builtin_pages[b.name]
        anchors[p] = {"overview", "layout", "constants", "constructors", "members", "indexing", "methods", "operators", "enums"}
        for c in b.constants:
            add_anchor(p, f"const-{slug(c.name)}")
        for m in b.members:
            add_anchor(p, f"member-{slug(m.name)}")
        for m in b.methods:
            add_anchor(p, f"method-{slug(m.name)}")
        for o in b.operators:
            suffix = f"-{slug(o.right_type)}" if o.right_type else ""
            add_anchor(p, f"op-{slug(o.name)}{suffix}")
            add_anchor(p, f"op-{slug(o.symbol)}")
        for e in b.enums:
            add_anchor(p, f"enum-{slug(e.name)}")
            for vname in e.values:
                add_anchor(p, f"enumval-{slug(vname)}")

    total_virtuals = 0
    for c in api.classes:
        p = class_pages[c.name]
        anchors[p] = {"overview", "construction", "properties", "methods", "virtuals", "signals", "enums", "constants", "ancestors"}
        for prop in c.properties:
            add_anchor(p, f"prop-{slug(prop.name)}")
        for m in c.methods:
            if classes_gen.is_callable(m):
                mname = cg.method_name(c.name, m.name)
                add_anchor(p, f"method-{slug(mname)}")
            elif classes_gen.is_typable_virtual(m):
                total_virtuals += 1
                vname = "on_" + m.name.lstrip("_")
                add_anchor(p, f"virtual-{slug(vname)}")
            else:
                add_anchor(p, f"virtual-{slug(m.name)}")
        for acc_name, _, _, _ in cg.accessors(c):
            add_anchor(p, f"method-{slug(acc_name)}")
        for s in c.signals:
            add_anchor(p, f"signal-{slug(s.name)}")
        for e in c.enums:
            add_anchor(p, f"enum-{slug(e.name)}")
            for vname in e.values:
                add_anchor(p, f"enumval-{slug(vname)}")
        for cname in c.constants:
            add_anchor(p, f"const-{slug(cname)}")

    renamed_methods = {}
    for c in api.classes:
        for m in c.methods:
            if classes_gen.is_callable(m):
                mname = cg.method_name(c.name, m.name)
                if mname != m.name:
                    renamed_methods[(c.name, m.name)] = mname

    resolver = Resolver(
        class_pages=class_pages,
        builtin_pages=builtin_pages,
        class_parents=class_parents,
        anchors=anchors,
        class_blood_names=class_blood_names,
        builtin_blood_names=builtin_blood_names,
        renamed_methods=renamed_methods,
    )

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ASSETS / "site.css", OUT / "site.css")
    shutil.copy2(ASSETS / "site.js", OUT / "site.js")
    shutil.copy2(ASSETS / "godot-logo-dark.svg", OUT / "godot-logo-dark.svg")
    shutil.copy2(ASSETS / "godot-logo-light.svg", OUT / "godot-logo-light.svg")

    search_pages = []
    search_groups = []

    stats = {
        "classes": len(api.classes),
        "builtins": len(api.builtins) + 1,
        "methods": sum(len(c.methods) for c in api.classes),
        "virtuals": total_virtuals,
        "utilities": len(api.utilities),
    }

    guide_pages = [
        guide.build_index(type_links, stats),
        guide.build_concepts(type_links),
        guide.build_init(type_links),
        guide.build_register(type_links),
        guide.build_instance(type_links),
        guide.build_obj(type_links),
        guide.build_meta(type_links),
        guide.build_internals(type_links),
    ]
    for gp in guide_pages:
        html_doc = render_shell(
            title=gp["title"],
            heading=gp["heading"],
            kind_prefix=gp["kind_prefix"],
            lead=gp["lead"],
            body=gp["body"],
            toc=gp["toc"],
            active_nav=gp["file"],
            depth=0,
            breadcrumbs=[("godot-blood", "index.html"), (gp["heading"], None)] if gp["file"] != "index.html" else None,
            show_godot_badge=(gp["file"] == "index.html"),
        )
        write_file(gp["file"], html_doc)
        search_pages.append(["M", gp["heading"], gp["file"]])
        members = [[k, n, a] for k, n, a in gp["search"] if k != "M"]
        if members:
            search_groups.append([gp["heading"], gp["file"], members])

    global_members = []
    util_parts = []
    for u in api.utilities:
        entry = bg.entries.get(f"u.{u.name}")
        sig = first_signature(entry.text) if entry else f"pub fn {u.name}(...)"
        desc = render_bbcode(u.description, resolver, "@GlobalScope", "")
        with_entry = bg.entries.get(f"u.{u.name}.with")
        extra_sig = ""
        if with_entry:
            wsig = first_signature(with_entry.text)
            wanc = f"fn-{slug(u.name)}_with"
            extra_sig = f'<div class="item-head" id="{wanc}"><span class="item-sig">{highlight_blood(wsig, type_links=type_links)}</span><span class="item-meta">variadic<a class="anchor" href="#{wanc}">#</a></span></div>'
            global_members.append(["U", f"{u.name}_with", wanc])
        anc = f"fn-{slug(u.name)}"
        global_members.append(["U", u.name, anc])
        util_parts.append(
            f'<div class="item" id="{anc}">'
            f'<div class="item-head"><span class="item-sig">{highlight_blood(sig, type_links=type_links)}</span>'
            f'<span class="item-meta"><a class="anchor" href="#{anc}">#</a></span></div>'
            f'{extra_sig}'
            f'<div class="item-body">{desc or "<p>Godot utility function.</p>"}</div></div>'
        )

    enum_parts = []
    for e in api.global_enums:
        eanc = f"enum-{slug(e.name)}"
        global_members.append(["G", e.name, eanc])
        kind_badge = '<span class="badge badge-virtual">Bitfield (.with / .has)</span>' if e.is_bitfield else '<span class="badge badge-copy">Enum</span>'
        rows = []
        for vname, val in e.values.items():
            vanc = f"enumval-{slug(vname)}"
            vdesc = render_bbcode(e.value_descriptions.get(vname, ""), resolver, "@GlobalScope", "")
            prefix_name = f"Variant.{vname}" if e.name.startswith("Variant.") else vname
            rows.append(f'<tr id="{vanc}"><td><code>godot.{html.escape(prefix_name)}</code></td><td><code>{val}</code></td><td>{vdesc}</td></tr>')
        enum_parts.append(
            f'<div class="item" id="{eanc}">'
            f'<div class="item-head"><span class="item-sig">{highlight_blood(f"pub struct {e.name} {{ pub value: i64 }}", type_links=type_links)}</span>'
            f'<span class="item-meta">{kind_badge}<a class="anchor" href="#{eanc}">#</a></span></div>'
            f'<div class="item-body"><div class="table-wrap"><table><thead><tr><th>Constant</th><th>Value</th><th>Description</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div></div></div>'
        )

    const_rows = []
    for cname, val in api.global_constants.items():
        canc = f"const-{slug(cname)}"
        global_members.append(["k", cname, canc])
        cdesc = render_bbcode(api.global_constant_descriptions.get(cname, ""), resolver, "@GlobalScope", "")
        const_rows.append(f'<tr id="{canc}"><td><code>{html.escape(cname)}</code></td><td><code>{val}</code></td><td>{cdesc}</td></tr>')

    global_body = (
        f'<h2 id="utilities">Utility Functions ({len(api.utilities)})<a class="anchor" href="#utilities">#</a></h2>'
        + "".join(util_parts)
        + f'<h2 id="enums">Global Enums &amp; Bitfields ({len(api.global_enums)})<a class="anchor" href="#enums">#</a></h2>'
        + "".join(enum_parts)
        + f'<h2 id="constants">Global Constants ({len(api.global_constants)})<a class="anchor" href="#constants">#</a></h2>'
        + f'<div class="table-wrap"><table><thead><tr><th>Name</th><th>Value</th><th>Description</th></tr></thead><tbody>{"".join(const_rows)}</tbody></table></div>'
    )
    write_file(
        "global.html",
        render_shell(
            title="global — godot-blood",
            heading="global",
            kind_prefix="Module",
            lead="Godot @GlobalScope utility functions, global enums, bitfields, and constants.",
            body=global_body,
            toc=[("utilities", f"Utilities ({len(api.utilities)})"), ("enums", f"Enums ({len(api.global_enums)})"), ("constants", f"Constants ({len(api.global_constants)})")],
            active_nav="global.html",
            depth=0,
            breadcrumbs=[("godot-blood", "index.html"), ("global", None)],
            ext_url=godot_class_url("@GlobalScope"),
        ),
    )
    search_pages.append(["M", "global", "global.html"])
    search_groups.append(["godot", "global.html", global_members])

    builtin_index_rows = []
    builtin_sidebar_links = [("builtin/Variant.html", "Variant")] + [
        (builtin_pages[b.name], builtin_blood_names[b.name])
        for b in sorted(api.builtins, key=lambda x: builtin_blood_names[x.name].lower())
    ]

    variant_body = f"""
<h2 id="overview">Overview<a class="anchor" href="#overview">#</a></h2>
<p><code>Variant</code> is Godot's dynamically typed tagged value container. In Blood it is a <code>linear struct</code> holding 3 <code>u64</code> words (24 bytes); every <code>Variant</code> must be released with <code>.release()</code> or consumed via <code>Variant.into&lt;T&gt;()</code>.</p>
{code_block(type_structs.get("Variant", "pub linear struct Variant { priv words: [u64; 3] }"), "blood", type_links=type_links, prefix="../")}
{guide.callout("warn", "RefCounted safety", "<p><code>Variant.to&lt;Object&gt;()</code> does not acquire a reference. Always call <code>v.to&lt;godot.Object&gt;().cast&lt;T&gt;()</code> before releasing <code>v</code>.</p>")}
<h2 id="methods">Ownership Methods<a class="anchor" href="#methods">#</a></h2>
<div class="item"><div class="item-head"><span class="item-sig">{highlight_blood("pub fn Variant.retain(value: Variant) -> Variant needs { Engine }", type_links=type_links, prefix="../")}</span></div><div class="item-body"><p>Creates an independent copy/reference of <code>value</code>.</p></div></div>
<div class="item"><div class="item-head"><span class="item-sig">{highlight_blood("pub fn Variant.release(move value: Variant) needs { Engine }", type_links=type_links, prefix="../")}</span></div><div class="item-body"><p>Destroys the Variant and releases any owned value inside it.</p></div></div>
<h2 id="conversions">Typed Conversions<a class="anchor" href="#conversions">#</a></h2>
<p>See <a href="../meta.html#variant"><code>meta</code> &rarr; Variant conversions</a> for <code>Variant.from&lt;T&gt;</code>, <code>Variant.to&lt;T&gt;</code>, <code>Variant.into&lt;T&gt;</code>, and <code>Variant.type_code</code>.</p>
<h2 id="enums">Related Enums<a class="anchor" href="#enums">#</a></h2>
<ul>
  <li><a href="../global.html#enum-Variant.Type"><code>Variant.Type</code></a></li>
  <li><a href="../global.html#enum-Variant.Operator"><code>Variant.Operator</code></a></li>
</ul>
"""
    write_file(
        "builtin/Variant.html",
        render_shell(
            title="Variant — builtin — godot-blood",
            heading="Variant",
            kind_prefix="Linear Struct",
            lead="Godot's dynamically typed tagged value container.",
            body=variant_body,
            toc=[("overview", "Overview"), ("methods", "Ownership"), ("conversions", "Conversions"), ("enums", "Related Enums")],
            active_nav="builtin/index.html",
            depth=1,
            breadcrumbs=[("godot-blood", "index.html"), ("builtin", "builtin/index.html"), ("Variant", None)],
            badges=[("linear", "linear (must release)"), ("editor", "24 bytes")],
            ext_url=godot_class_url("Variant"),
            extra_sidebar=("Builtins", builtin_sidebar_links),
        ),
    )
    search_pages.append(["B", "Variant", "builtin/Variant.html"])
    builtin_index_rows.append(
        '<tr data-filter-text="variant linear dynamic" data-filter-tags="linear">'
        '<td><a href="Variant.html"><code>Variant</code></a></td>'
        '<td><span class="badge badge-linear">linear</span></td>'
        '<td>24 B</td>'
        '<td>Godot dynamically typed tagged value container.</td></tr>'
    )

    for b in sorted(api.builtins, key=lambda x: builtin_blood_names[x.name].lower()):
        bname = builtin_blood_names[b.name]
        page = builtin_pages[b.name]
        is_linear = b.has_destructor
        badges = [("linear", "linear (must release)") if is_linear else ("copy", "Copy"), ("editor", f"{b.size} bytes")]
        if b.is_keyed:
            badges.append(("virtual", "Keyed"))
        if b.index_type:
            badges.append(("ref", f"Indexed ({b.index_type})"))

        toc = [("overview", "Overview")]
        sections = []
        b_members = []

        overview_html = render_bbcode(b.description, resolver, b.name, "../")
        if b.name == "Basis":
            overview_html += guide.callout(
                "warn",
                "Rows vs. GDScript columns",
                '<p><code>godot.Basis</code> exposes fields <code>row_x</code>, <code>row_y</code>, <code>row_z</code> matching Godot\'s C++ memory layout. '
                'In GDScript, <code>basis.x</code> is the first <em>column</em>. Use <code>Basis.x(b)</code> / <code>Basis.set_x(mut b, v)</code> for column access.</p>',
            )
        if b.name == "String":
            overview_html += guide.callout(
                "note",
                "String helpers",
                '<p>Convert between Blood <code>str</code> and <code>GString</code> using <a href="../meta.html#fn-gstring-from-str"><code>GString.from_str</code></a>, '
                '<a href="../meta.html#fn-gstring-to-str"><code>GString.to_str</code></a>, and <a href="../meta.html#fn-gstring-into-str"><code>GString.into_str</code></a>. '
                'Functions taking <code>&lt;A: ?Discard + Text&gt;</code> accept Blood <code>str</code> directly.</p>',
            )
        if b.name == "PackedVector2Array":
            overview_html += guide.callout(
                "note",
                "Bulk slice helpers",
                '<p>Use <a href="../meta.html#fn-packed-v2-from-slice"><code>PackedVector2Array.from_slice</code></a> and '
                '<a href="../meta.html#fn-packed-v2-to-vec"><code>PackedVector2Array.to_vec</code></a> for single-copy bulk transfers.</p>',
            )
        sections.append(f'<h2 id="overview">Overview<a class="anchor" href="#overview">#</a></h2>{overview_html or "<p>Godot builtin type.</p>"}')

        if bname in type_structs:
            toc.append(("layout", "Struct Layout"))
            extra_own = ""
            if is_linear:
                extra_own = f'<p>Call <code>value.retain()</code> to clone a reference and <code>value.release()</code> (or <code>defer value.release()</code>) to destroy it.</p>'
            sections.append(
                f'<h2 id="layout">Struct Layout<a class="anchor" href="#layout">#</a></h2>'
                + code_block(type_structs[bname], "blood", type_links=type_links, prefix="../")
                + extra_own
            )

        if b.constants:
            toc.append(("constants", f"Constants ({len(b.constants)})"))
            rows = []
            for k in b.constants:
                entry = bg.entries.get(f"k.{b.name}.{k.name}")
                sig = entry.text.strip() if entry else f"pub const {bname}.{k.name}: {k.type}"
                anc = f"const-{slug(k.name)}"
                b_members.append(["k", k.name, anc])
                desc = render_bbcode(k.description, resolver, b.name, "../")
                rows.append(f'<tr id="{anc}"><td><code>{highlight_blood(sig, type_links=type_links, prefix="../")}</code></td><td>{desc}</td></tr>')
            sections.append(
                f'<h2 id="constants">Constants ({len(b.constants)})<a class="anchor" href="#constants">#</a></h2>'
                f'<div class="table-wrap"><table><thead><tr><th>Definition</th><th>Description</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
            )

        if b.constructors:
            toc.append(("constructors", f"Constructors ({len(b.constructors)})"))
            c_items = []
            for c in b.constructors:
                entry = bg.entries.get(f"c.{b.name}.{c.index}")
                sig = first_signature(entry.text) if entry else f"pub fn {bname}.new(...)"
                cname = entry.name.split(".", 1)[-1] if entry and "." in entry.name else f"ctor_{c.index}"
                anc = f"ctor-{c.index}"
                b_members.append(["c", cname, anc])
                desc = render_bbcode(c.description, resolver, b.name, "../")
                c_items.append(
                    f'<div class="item" id="{anc}">'
                    f'<div class="item-head"><span class="item-sig">{highlight_blood(sig, type_links=type_links, prefix="../")}</span>'
                    f'<span class="item-meta"><a class="anchor" href="#{anc}">#</a></span></div>'
                    + (f'<div class="item-body">{desc}</div>' if desc else "")
                    + '</div>'
                )
            sections.append(f'<h2 id="constructors">Constructors ({len(b.constructors)})<a class="anchor" href="#constructors">#</a></h2>' + "".join(c_items))

        if b.members:
            toc.append(("members", f"Members ({len(b.members)})"))
            m_items = []
            for mem in b.members:
                get_e = bg.entries.get(f"p.{b.name}.{mem.name}")
                set_e = bg.entries.get(f"p.{b.name}.{mem.name}.set")
                anc = f"member-{slug(mem.name)}"
                b_members.append(["p", mem.name, anc])
                sigs = []
                if get_e:
                    sigs.append(first_signature(get_e.text))
                if set_e:
                    sigs.append(first_signature(set_e.text))
                desc = render_bbcode(mem.description, resolver, b.name, "../")
                m_items.append(
                    f'<div class="item" id="{anc}">'
                    f'<div class="item-head"><span class="item-sig">{highlight_blood(chr(10).join(sigs), type_links=type_links, prefix="../")}</span>'
                    f'<span class="item-meta"><a class="anchor" href="#{anc}">#</a></span></div>'
                    + (f'<div class="item-body">{desc}</div>' if desc else "")
                    + '</div>'
                )
            sections.append(f'<h2 id="members">Members ({len(b.members)})<a class="anchor" href="#members">#</a></h2>' + "".join(m_items))

        idx_entries = [bg.entries[k] for k in sorted(bg.entries) if k == f"i.{b.name}" or k.startswith(f"i.{b.name}.")]
        if idx_entries:
            toc.append(("indexing", f"Indexing ({len(idx_entries)})"))
            i_sigs = "\n".join(first_signature(e.text) for e in idx_entries)
            sections.append(
                f'<h2 id="indexing">Indexing &amp; Keyed Access<a class="anchor" href="#indexing">#</a></h2>'
                + code_block(i_sigs, "blood", type_links=type_links, prefix="../")
            )

        if b.methods:
            toc.append(("methods", f"Methods ({len(b.methods)})"))
            meth_items = []
            for m in b.methods:
                entry = bg.entries.get(f"m.{b.name}.{m.name}")
                sig = first_signature(entry.text) if entry else f"pub fn {bname}.{m.name}(...)"
                def_entry = bg.entries.get(f"m.{b.name}.{m.name}.default")
                with_entry = bg.entries.get(f"m.{b.name}.{m.name}.with")
                anc = f"method-{slug(m.name)}"
                b_members.append(["m", m.name, anc])
                extra_heads = ""
                if def_entry:
                    extra_heads += f'<div class="item-head"><span class="item-sig">{highlight_blood(first_signature(def_entry.text), type_links=type_links, prefix="../")}</span><span class="item-meta">default args</span></div>'
                if with_entry:
                    extra_heads += f'<div class="item-head"><span class="item-sig">{highlight_blood(first_signature(with_entry.text), type_links=type_links, prefix="../")}</span><span class="item-meta">variadic</span></div>'
                desc = render_bbcode(m.description, resolver, b.name, "../")
                meth_items.append(
                    f'<div class="item" id="{anc}">'
                    f'<div class="item-head"><span class="item-sig">{highlight_blood(sig, type_links=type_links, prefix="../")}</span>'
                    f'<span class="item-meta"><a class="anchor" href="#{anc}">#</a></span></div>'
                    f'{extra_heads}'
                    + (f'<div class="item-body">{desc}</div>' if desc else "")
                    + '</div>'
                )
            sections.append(f'<h2 id="methods">Methods ({len(b.methods)})<a class="anchor" href="#methods">#</a></h2>' + "".join(meth_items))

        if b.operators:
            toc.append(("operators", f"Operators ({len(b.operators)})"))
            op_rows = []
            for o in b.operators:
                key = f"o.{b.name}.{o.name}.{o.right_type}" if o.right_type else f"o.{b.name}.{o.name}"
                entry = bg.entries.get(key)
                sig = first_signature(entry.text) if entry else f"pub fn {bname}.{o.name}(...)"
                suffix = f"-{slug(o.right_type)}" if o.right_type else ""
                anc = f"op-{slug(o.name)}{suffix}"
                sym = OPERATOR_SYMBOLS.get(o.name, o.symbol)
                rhs = f" {o.right_type}" if o.right_type else ""
                gd_expr = f"{sym} {b.name}" if o.symbol.startswith("unary") or o.symbol in ("~", "not") else f"{b.name} {sym}{rhs}"
                desc = render_bbcode(o.description, resolver, b.name, "../")
                op_rows.append(
                    f'<tr id="{anc}"><td><code>{html.escape(gd_expr)}</code></td>'
                    f'<td><code>{highlight_blood(sig, type_links=type_links, prefix="../")}</code></td>'
                    f'<td>{desc}</td></tr>'
                )
            sections.append(
                f'<h2 id="operators">Operators ({len(b.operators)})<a class="anchor" href="#operators">#</a></h2>'
                f'<div class="table-wrap"><table><thead><tr><th>Godot Operator</th><th>Blood Function</th><th>Description</th></tr></thead><tbody>{"".join(op_rows)}</tbody></table></div>'
            )

        if b.enums:
            toc.append(("enums", f"Enums ({len(b.enums)})"))
            e_items = []
            for e in b.enums:
                eanc = f"enum-{slug(e.name)}"
                b_members.append(["e", e.name, eanc])
                rows = []
                for vname, val in e.values.items():
                    vanc = f"enumval-{slug(vname)}"
                    vdesc = render_bbcode(e.value_descriptions.get(vname, ""), resolver, b.name, "../")
                    rows.append(f'<tr id="{vanc}"><td><code>godot.{html.escape(bname)}.{html.escape(vname)}</code></td><td><code>{val}</code></td><td>{vdesc}</td></tr>')
                e_items.append(
                    f'<div class="item" id="{eanc}">'
                    f'<div class="item-head"><span class="item-sig">{html.escape(bname)}.{html.escape(e.name)}</span><span class="item-meta"><a class="anchor" href="#{eanc}">#</a></span></div>'
                    f'<div class="item-body"><div class="table-wrap"><table><thead><tr><th>Constant</th><th>Value</th><th>Description</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div></div></div>'
                )
            sections.append(f'<h2 id="enums">Enums ({len(b.enums)})<a class="anchor" href="#enums">#</a></h2>' + "".join(e_items))

        lead = render_bbcode(b.brief_description, resolver, b.name, "../")
        if lead.startswith("<p>") and lead.endswith("</p>"):
            lead = lead[3:-4]
        write_file(
            page,
            render_shell(
                title=f"{bname} — builtin — godot-blood",
                heading=bname,
                kind_prefix="Linear Struct" if is_linear else "Struct",
                lead=lead,
                body="\n".join(sections),
                toc=toc,
                active_nav="builtin/index.html",
                depth=1,
                breadcrumbs=[("godot-blood", "index.html"), ("builtin", "builtin/index.html"), (bname, None)],
                badges=badges,
                ext_url=godot_class_url(b.name),
                extra_sidebar=("Builtins", builtin_sidebar_links),
            ),
        )
        search_pages.append(["B", bname, page])
        if b_members:
            search_groups.append([bname, page, b_members])
        tag = "linear" if is_linear else "copy"
        brief_plain = html.escape(re.sub(r'\[[^\]]+\]', '', b.brief_description).strip())
        builtin_index_rows.append(
            f'<tr data-filter-text="{html.escape(bname.lower())} {html.escape(b.name.lower())}" data-filter-tags="{tag}">'
            f'<td><a href="{html.escape(bname)}.html"><code>{html.escape(bname)}</code></a>'
            + (f' <span class="search-item-owner">(Godot {html.escape(b.name)})</span>' if bname != b.name else "")
            + f'</td><td><span class="badge badge-{tag}">{tag}</span></td>'
            f'<td>{b.size} B</td><td>{brief_plain}</td></tr>'
        )

    builtin_index_body = f"""
<div class="filter-bar">
  <input class="filter-input" id="page-filter" type="search" placeholder="Filter builtins by name...">
  <div class="tab-group">
    <button class="filter-pill active" data-tag="all" type="button">All ({len(api.builtins) + 1})</button>
    <button class="filter-pill" data-tag="copy" type="button">Copy</button>
    <button class="filter-pill" data-tag="linear" type="button">Linear</button>
  </div>
  <span class="filter-count" id="filter-count">{len(api.builtins) + 1} of {len(api.builtins) + 1} shown</span>
</div>
<div class="table-wrap">
  <table class="table-fixed">
    <colgroup><col style="width:24%"><col style="width:14%"><col style="width:10%"><col style="width:52%"></colgroup>
    <thead><tr><th>Type</th><th>Ownership</th><th>Size</th><th>Summary</th></tr></thead>
    <tbody>{"".join(builtin_index_rows)}</tbody>
  </table>
</div>
"""
    write_file(
        "builtin/index.html",
        render_shell(
            title="builtin — godot-blood",
            heading="builtin",
            kind_prefix="Module",
            lead="All 38 Godot builtin types plus Variant. Copy structs store plain math values; linear structs require release().",
            body=builtin_index_body,
            toc=[],
            active_nav="builtin/index.html",
            depth=1,
            breadcrumbs=[("godot-blood", "index.html"), ("builtin", None)],
        ),
    )
    search_pages.append(["M", "builtin", "builtin/index.html"])

    class_index_rows = []
    for c in sorted(api.classes, key=lambda x: class_blood_names[x.name].lower()):
        cname = class_blood_names[c.name]
        page = class_pages[c.name]
        is_singleton = c.name in api.singletons
        is_counted = cg.is_counted(c.name) if c.name != "Object" else False
        is_editor = c.api_type == "editor"
        is_inherited = c.name in inherited_set
        is_abstract = (not c.is_instantiable) and (not is_singleton) and (c.name != "Object")

        badges = []
        if is_singleton:
            badges.append(("singleton", "Singleton"))
        if is_counted:
            badges.append(("ref", "RefCounted (linear)"))
        elif not is_singleton:
            badges.append(("manual", "Manual (Copy)"))
        if is_abstract:
            badges.append(("abstract", "Abstract"))
        if is_editor:
            badges.append(("editor", "Editor"))
        if is_inherited:
            badges.append(("inherited", "Direct inherited methods"))

        chain = list(cg.chain(c.name))
        chain_links = " &rarr; ".join(
            f'<a href="{html.escape(class_blood_names[anc])}.html"><code>{html.escape(class_blood_names[anc])}</code></a>'
            if anc != c.name else f'<strong><code>{html.escape(cname)}</code></strong>'
            for anc in reversed(chain)
        )
        direct_kids = subclasses[c.name]
        kids_html = ""
        if direct_kids:
            chips = "".join(
                f'<a class="chip" href="{html.escape(class_blood_names[k])}.html">{html.escape(class_blood_names[k])}</a>'
                for k in direct_kids[:40]
            )
            if len(direct_kids) > 40:
                extra_chips = "".join(
                    f'<a class="chip" href="{html.escape(class_blood_names[k])}.html">{html.escape(class_blood_names[k])}</a>'
                    for k in direct_kids[40:]
                )
                chips += f'<details><summary>Show all {len(direct_kids)} direct subclasses</summary><div class="chip-list">{extra_chips}</div></details>'
            kids_html = f'<div class="hierarchy-row"><span class="hierarchy-label">Inherited by ({len(direct_kids)}):</span> <span class="chip-list">{chips}</span></div>'

        hierarchy_box = (
            f'<div class="hierarchy-box">'
            f'<div class="hierarchy-row"><span class="hierarchy-label">Inherits:</span> {chain_links}</div>'
            f'{kids_html}'
            f'</div>'
        )

        if is_singleton:
            construct_html = (
                f'<p><strong>Singleton.</strong> Access the shared engine instance via <code>{html.escape(cname)}.singleton()</code>. Do not free singletons.</p>'
                + code_block(f"let engine_obj = godot.{cname}.singleton()", "blood", type_links=type_links, prefix="../")
            )
        elif c.name == "Object":
            construct_html = (
                '<p><strong>Manual root class.</strong> <code>Object</code> is a non-owning <code>Copy</code> handle. Allocate with <code>godot.Object.new()</code> and destroy with <code>obj.free()</code>. See <a href="../obj.html"><code>obj</code></a> for <code>cast</code>, <code>from_instance_id</code>, and liveness rules.</p>'
                + code_block("let obj = godot.Object.new()\nobj.free()", "blood", type_links=type_links, prefix="../")
            )
        elif is_counted and c.is_instantiable:
            construct_html = (
                f'<p><strong>Reference-counted (<code>linear struct</code>).</strong> Allocate with <code>godot.{html.escape(cname)}.new()</code>, clone a reference with <code>.retain()</code>, and release with <code>defer x.release()</code>.</p>'
                + code_block(f"let value = godot.{cname}.new()\ndefer value.release()", "blood", type_links=type_links, prefix="../")
            )
        elif is_counted and not c.is_instantiable:
            construct_html = (
                f'<p><strong>Reference-counted (<code>linear struct</code>), abstract.</strong> Cannot be created directly via <code>.new()</code>; obtain an instance from Godot APIs or a subclass and release it with <code>.release()</code>.</p>'
            )
        elif c.is_instantiable:
            construct_html = (
                f'<p><strong>Manually managed (<code>Copy</code> handle).</strong> Allocate with <code>godot.{html.escape(cname)}.new()</code>. Attach it to the scene tree or destroy it with <code>.free()</code>.</p>'
                + code_block(f"let item = godot.{cname}.new()\nitem.free()", "blood", type_links=type_links, prefix="../")
            )
        else:
            construct_html = (
                f'<p><strong>Abstract / not directly instantiable.</strong> Obtain a handle from Godot or a concrete subclass.</p>'
            )

        toc = [("overview", "Overview"), ("construction", "Construction")]
        sections = []
        c_members = []

        overview_desc = render_bbcode(c.description, resolver, c.name, "../")
        sections.append(f'<h2 id="overview">Overview<a class="anchor" href="#overview">#</a></h2>{hierarchy_box}{overview_desc}')
        sections.append(f'<h2 id="construction">Construction &amp; Memory<a class="anchor" href="#construction">#</a></h2>{construct_html}')

        prop_desc_by_accessor = {}
        if c.properties:
            toc.append(("properties", f"Properties ({len(c.properties)})"))
            p_rows = []
            for prop in c.properties:
                panc = f"prop-{slug(prop.name)}"
                c_members.append(["p", prop.name, panc])
                acc_links = []
                if prop.getter:
                    gname = cg.method_name(c.name, prop.getter)
                    ganc = f"method-{slug(gname)}"
                    if ganc in anchors[page]:
                        acc_links.append(f'get: <a href="#{ganc}"><code>{html.escape(gname)}</code></a>')
                    else:
                        acc_links.append(f'get: <code>{html.escape(prop.getter)}</code>')
                    if prop.description:
                        prop_desc_by_accessor[prop.getter] = ("Getter", prop.name, prop.description)
                if prop.setter:
                    sname = cg.method_name(c.name, prop.setter)
                    sanc = f"method-{slug(sname)}"
                    if sanc in anchors[page]:
                        acc_links.append(f'set: <a href="#{sanc}"><code>{html.escape(sname)}</code></a>')
                    else:
                        acc_links.append(f'set: <code>{html.escape(prop.setter)}</code>')
                    if prop.description:
                        prop_desc_by_accessor[prop.setter] = ("Setter", prop.name, prop.description)
                pdesc = render_bbcode(prop.description, resolver, c.name, "../")
                ptype_html = highlight_blood(prop.type, type_links=type_links, prefix="../")
                p_rows.append(
                    f'<tr id="{panc}"><td><code>{html.escape(prop.name)}</code></td>'
                    f'<td><code>{ptype_html}</code></td>'
                    f'<td>{"<br>".join(acc_links)}</td>'
                    f'<td>{pdesc}</td></tr>'
                )
            sections.append(
                f'<h2 id="properties">Properties ({len(c.properties)})<a class="anchor" href="#properties">#</a></h2>'
                f'<div class="table-wrap"><table><thead><tr><th>Property</th><th>Type</th><th>Accessors</th><th>Description</th></tr></thead><tbody>{"".join(p_rows)}</tbody></table></div>'
            )

        callable_methods = [m for m in c.methods if classes_gen.is_callable(m)]
        indexed_accessors = list(cg.accessors(c))
        if callable_methods or indexed_accessors:
            total_m = len(callable_methods) + len(indexed_accessors)
            toc.append(("methods", f"Methods ({total_m})"))
            m_items = []
            for m in callable_methods:
                mname = cg.method_name(c.name, m.name)
                anc = f"method-{slug(mname)}"
                c_members.append(["m", mname, anc])
                sig = first_signature(cg.method(c, m))
                meta_tags = []
                if m.is_static:
                    meta_tags.append('<span class="badge badge-singleton">static</span>')
                if m.is_vararg:
                    meta_tags.append('<span class="badge badge-virtual">vararg</span>')
                if m.description:
                    desc_html = render_bbcode(m.description, resolver, c.name, "../")
                elif m.name in prop_desc_by_accessor:
                    role, pname, ptext = prop_desc_by_accessor[m.name]
                    desc_html = (
                        f'<p><em>{role} for property <a href="#prop-{slug(pname)}"><code>{html.escape(pname)}</code></a>.</em></p>'
                        + render_bbcode(ptext, resolver, c.name, "../")
                    )
                else:
                    desc_html = ""
                m_items.append(
                    f'<div class="item" id="{anc}">'
                    f'<div class="item-head"><span class="item-sig">{highlight_blood(sig, type_links=type_links, prefix="../")}</span>'
                    f'<span class="item-meta">{"".join(meta_tags)}<a class="anchor" href="#{anc}">#</a></span></div>'
                    + (f'<div class="item-body">{desc_html}</div>' if desc_html else "")
                    + '</div>'
                )
            for acc_name, owner, acc_m, acc_idx in indexed_accessors:
                anc = f"method-{slug(acc_name)}"
                c_members.append(["m", acc_name, anc])
                sig = first_signature(cg.accessor(c, acc_name, owner, acc_m, acc_idx))
                m_items.append(
                    f'<div class="item" id="{anc}">'
                    f'<div class="item-head"><span class="item-sig">{highlight_blood(sig, type_links=type_links, prefix="../")}</span>'
                    f'<span class="item-meta">indexed property<a class="anchor" href="#{anc}">#</a></span></div></div>'
                )
            sections.append(f'<h2 id="methods">Methods ({total_m})<a class="anchor" href="#methods">#</a></h2>' + "".join(m_items))

        virtual_methods = [m for m in c.methods if m.is_virtual]
        if virtual_methods:
            toc.append(("virtuals", f"Virtuals ({len(virtual_methods)})"))
            v_items = []
            for m in virtual_methods:
                desc_html = render_bbcode(m.description, resolver, c.name, "../")
                if classes_gen.is_typable_virtual(m):
                    vname = "on_" + m.name.lstrip("_")
                    anc = f"virtual-{slug(vname)}"
                    c_members.append(["v", vname, anc])
                    sig = first_signature(cg.virtual(c, m))
                    v_items.append(
                        f'<div class="item" id="{anc}">'
                        f'<div class="item-head"><span class="item-sig">{highlight_blood(sig, type_links=type_links, prefix="../")}</span>'
                        f'<span class="item-meta"><span class="badge badge-virtual">Godot {html.escape(m.name)}</span><a class="anchor" href="#{anc}">#</a></span></div>'
                        + (f'<div class="item-body">{desc_html}</div>' if desc_html else "")
                        + '</div>'
                    )
                else:
                    anc = f"virtual-{slug(m.name)}"
                    v_items.append(
                        f'<div class="item" id="{anc}">'
                        f'<div class="item-head"><span class="item-sig">Godot virtual {html.escape(m.name)} (raw pointer signature)</span>'
                        f'<span class="item-meta"><span class="badge badge-editor">no on_&lt;virtual&gt;</span><a class="anchor" href="#{anc}">#</a></span></div>'
                        f'<div class="item-body"><p>This Godot virtual callback takes or returns a raw C pointer and does not have a generated typed <code>on_&lt;virtual&gt;</code> wrapper.</p>{desc_html}</div></div>'
                    )
            sections.append(f'<h2 id="virtuals">Virtual Callbacks ({len(virtual_methods)})<a class="anchor" href="#virtuals">#</a></h2>' + "".join(v_items))

        if c.signals:
            toc.append(("signals", f"Signals ({len(c.signals)})"))
            s_items = []
            for s in c.signals:
                anc = f"signal-{slug(s.name)}"
                c_members.append(["s", s.name, anc])
                arg_str = ", ".join(f"{a.name}: {a.type}" for a in s.arguments)
                sig_line = f'signal {s.name}({arg_str})'
                sdesc = render_bbcode(s.description, resolver, c.name, "../")
                s_items.append(
                    f'<div class="item" id="{anc}">'
                    f'<div class="item-head"><span class="item-sig">{highlight_blood(sig_line, type_links=type_links, prefix="../")}</span>'
                    f'<span class="item-meta"><a class="anchor" href="#{anc}">#</a></span></div>'
                    + (f'<div class="item-body">{sdesc}</div>' if sdesc else "")
                    + '</div>'
                )
            sections.append(f'<h2 id="signals">Signals ({len(c.signals)})<a class="anchor" href="#signals">#</a></h2>' + "".join(s_items))

        if c.enums:
            toc.append(("enums", f"Enums ({len(c.enums)})"))
            e_items = []
            for e in c.enums:
                eanc = f"enum-{slug(e.name)}"
                c_members.append(["e", e.name, eanc])
                kind_badge = '<span class="badge badge-virtual">Bitfield (.with / .has)</span>' if e.is_bitfield else '<span class="badge badge-copy">Enum</span>'
                rows = []
                for vname, val in e.values.items():
                    vanc = f"enumval-{slug(vname)}"
                    vdesc = render_bbcode(e.value_descriptions.get(vname, ""), resolver, c.name, "../")
                    rows.append(f'<tr id="{vanc}"><td><code>godot.{html.escape(cname)}.{html.escape(vname)}</code></td><td><code>{val}</code></td><td>{vdesc}</td></tr>')
                e_items.append(
                    f'<div class="item" id="{eanc}">'
                    f'<div class="item-head"><span class="item-sig">{highlight_blood(f"pub struct {cname}.{e.name} {{ pub value: i64 }}", type_links=type_links, prefix="../")}</span>'
                    f'<span class="item-meta">{kind_badge}<a class="anchor" href="#{eanc}">#</a></span></div>'
                    f'<div class="item-body"><div class="table-wrap"><table><thead><tr><th>Constant</th><th>Value</th><th>Description</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div></div></div>'
                )
            sections.append(f'<h2 id="enums">Enums &amp; Bitfields ({len(c.enums)})<a class="anchor" href="#enums">#</a></h2>' + "".join(e_items))

        if c.constants:
            toc.append(("constants", f"Constants ({len(c.constants)})"))
            k_rows = []
            for kname, val in c.constants.items():
                kanc = f"const-{slug(kname)}"
                c_members.append(["k", kname, kanc])
                kdesc = render_bbcode(c.constant_descriptions.get(kname, ""), resolver, c.name, "../")
                k_rows.append(f'<tr id="{kanc}"><td><code>godot.{html.escape(cname)}.{html.escape(kname)}</code></td><td><code>{val}</code></td><td>{kdesc}</td></tr>')
            sections.append(
                f'<h2 id="constants">Constants ({len(c.constants)})<a class="anchor" href="#constants">#</a></h2>'
                f'<div class="table-wrap"><table><thead><tr><th>Constant</th><th>Value</th><th>Description</th></tr></thead><tbody>{"".join(k_rows)}</tbody></table></div>'
            )

        ancestors = chain[1:]
        if ancestors:
            toc.append(("ancestors", f"Inherited ({len(ancestors)})"))
            anc_rows = []
            for anc in ancestors:
                ac = class_by_name[anc]
                abname = class_blood_names[anc]
                mc = sum(1 for m in ac.methods if classes_gen.is_callable(m) and not m.is_static)
                vc = sum(1 for m in ac.methods if classes_gen.is_typable_virtual(m))
                upcast = f"x.as_{classes_gen.snake(anc)}()"
                access_note = "Direct on this type or " + f"<code>{html.escape(upcast)}</code>" if is_inherited else f"Via <code>{html.escape(upcast)}</code>"
                anc_rows.append(
                    f'<tr><td><a href="{html.escape(abname)}.html"><code>{html.escape(abname)}</code></a></td>'
                    f'<td>{mc} methods, {vc} virtuals</td>'
                    f'<td>{access_note}</td></tr>'
                )
            sections.append(
                f'<h2 id="ancestors">Inherited Ancestors ({len(ancestors)})<a class="anchor" href="#ancestors">#</a></h2>'
                f'<div class="table-wrap"><table><thead><tr><th>Ancestor</th><th>Members</th><th>Access in Blood</th></tr></thead><tbody>{"".join(anc_rows)}</tbody></table></div>'
            )

        lead = render_bbcode(c.brief_description, resolver, c.name, "../")
        if lead.startswith("<p>") and lead.endswith("</p>"):
            lead = lead[3:-4]
        if c.name != cname:
            lead = f"{lead} (Godot class <code>{html.escape(c.name)}</code>)"

        write_file(
            page,
            render_shell(
                title=f"{cname} — classes — godot-blood",
                heading=cname,
                kind_prefix="Singleton" if is_singleton else ("Linear Class" if is_counted else "Class"),
                lead=lead,
                body="\n".join(sections),
                toc=toc,
                active_nav="classes/index.html",
                depth=1,
                breadcrumbs=[("godot-blood", "index.html"), ("classes", "classes/index.html"), (cname, None)],
                badges=badges,
                ext_url=godot_class_url(c.name),
            ),
        )
        search_pages.append(["C", cname, page])
        if c_members:
            search_groups.append([cname, page, c_members])

        tags = []
        if is_singleton:
            tags.append("singleton")
        if is_counted:
            tags.append("refcounted")
        elif not is_singleton:
            tags.append("manual")
        if is_inherited:
            tags.append("inherited")
        if is_editor:
            tags.append("editor")
        parent_cell = f'<a href="{html.escape(class_blood_names[c.inherits])}.html"><code>{html.escape(class_blood_names[c.inherits])}</code></a>' if c.inherits else "&mdash;"
        brief_plain = html.escape(re.sub(r'\[[^\]]+\]', '', c.brief_description).strip())
        badge_cell = " ".join(f'<span class="badge badge-{cls}">{html.escape(txt.split(" ")[0])}</span>' for cls, txt in badges[:2])
        class_index_rows.append(
            f'<tr data-filter-text="{html.escape(cname.lower())} {html.escape(c.name.lower())}" data-filter-tags="{" ".join(tags)}">'
            f'<td><a href="{html.escape(cname)}.html"><code>{html.escape(cname)}</code></a></td>'
            f'<td>{parent_cell}</td>'
            f'<td>{badge_cell}</td>'
            f'<td>{brief_plain}</td></tr>'
        )

    classes_index_body = f"""
<div class="filter-bar">
  <input class="filter-input" id="page-filter" type="search" placeholder="Filter {len(api.classes):,} classes by name...">
  <div class="tab-group">
    <button class="filter-pill active" data-tag="all" type="button">All ({len(api.classes):,})</button>
    <button class="filter-pill" data-tag="singleton" type="button">Singletons ({len(api.singletons)})</button>
    <button class="filter-pill" data-tag="refcounted" type="button">RefCounted</button>
    <button class="filter-pill" data-tag="manual" type="button">Manual</button>
    <button class="filter-pill" data-tag="inherited" type="button">Direct Inherited ({len(inherited_set)})</button>
    <button class="filter-pill" data-tag="editor" type="button">Editor</button>
  </div>
  <span class="filter-count" id="filter-count">{len(api.classes):,} of {len(api.classes):,} shown</span>
</div>
<div class="table-wrap">
  <table class="table-fixed">
    <colgroup><col style="width:26%"><col style="width:20%"><col style="width:14%"><col style="width:40%"></colgroup>
    <thead><tr><th>Class</th><th>Parent</th><th>Memory / Role</th><th>Summary</th></tr></thead>
    <tbody>{"".join(class_index_rows)}</tbody>
  </table>
</div>
"""
    write_file(
        "classes/index.html",
        render_shell(
            title="classes — godot-blood",
            heading="classes",
            kind_prefix="Module",
            lead=f"All {len(api.classes):,} Godot 4.7.2 engine classes generated into the godot namespace.",
            body=classes_index_body,
            toc=[],
            active_nav="classes/index.html",
            depth=1,
            breadcrumbs=[("godot-blood", "index.html"), ("classes", None)],
        ),
    )
    search_pages.append(["M", "classes", "classes/index.html"])

    all_builtins = sorted(
        [(builtin_blood_names[b.name], builtin_pages[b.name]) for b in api.builtins] + [("Variant", "builtin/Variant.html")],
        key=lambda x: x[0].lower(),
    )
    all_classes = sorted([(class_blood_names[c.name], class_pages[c.name]) for c in api.classes], key=lambda x: x[0].lower())
    all_utils = sorted([(u.name, f"global.html#fn-{slug(u.name)}") for u in api.utilities], key=lambda x: x[0].lower())
    all_enums = sorted([(e.name, f"global.html#enum-{slug(e.name)}") for e in api.global_enums], key=lambda x: x[0].lower())

    def alpha_links(items, tag):
        return "".join(
            f'<a href="{href}" data-filter-text="{html.escape(name.lower())}" data-filter-tags="{tag}">{html.escape(name)}</a>'
            for name, href in items
        )

    module_items = [(label, path) for path, label in CORE_MODULES + [m for m in API_MODULES if m[0] != "all.html"]]
    total_all = len(module_items) + len(all_builtins) + len(all_classes) + len(all_utils) + len(all_enums)
    all_body = f"""
<div class="filter-bar">
  <input class="filter-input" id="page-filter" type="search" placeholder="Filter all {total_all:,} top-level items...">
  <div class="tab-group">
    <button class="filter-pill active" data-tag="all" type="button">All ({total_all:,})</button>
    <button class="filter-pill" data-tag="class" type="button">Classes ({len(all_classes):,})</button>
    <button class="filter-pill" data-tag="builtin" type="button">Builtins ({len(all_builtins)})</button>
    <button class="filter-pill" data-tag="utility" type="button">Utilities ({len(all_utils)})</button>
    <button class="filter-pill" data-tag="enum" type="button">Global Enums ({len(all_enums)})</button>
  </div>
  <span class="filter-count" id="filter-count">{total_all:,} of {total_all:,} shown</span>
</div>
<h2 id="all-modules">Modules &amp; Guides<a class="anchor" href="#all-modules">#</a></h2>
<div class="alpha-list">{alpha_links(module_items, "module")}</div>
<h2 id="all-builtins">Builtins ({len(all_builtins)})<a class="anchor" href="#all-builtins">#</a></h2>
<div class="alpha-list">{alpha_links(all_builtins, "builtin")}</div>
<h2 id="all-utilities">Utility Functions ({len(all_utils)})<a class="anchor" href="#all-utilities">#</a></h2>
<div class="alpha-list">{alpha_links(all_utils, "utility")}</div>
<h2 id="all-enums">Global Enums ({len(all_enums)})<a class="anchor" href="#all-enums">#</a></h2>
<div class="alpha-list">{alpha_links(all_enums, "enum")}</div>
<h2 id="all-classes">Engine Classes ({len(all_classes):,})<a class="anchor" href="#all-classes">#</a></h2>
<div class="alpha-list">{alpha_links(all_classes, "class")}</div>
"""
    write_file(
        "all.html",
        render_shell(
            title="All Items — godot-blood",
            heading="All Items",
            kind_prefix="Index",
            lead="Flat alphabetical index of every module, builtin, utility function, global enum, and engine class.",
            body=all_body,
            toc=[
                ("all-modules", "Modules"),
                ("all-builtins", f"Builtins ({len(all_builtins)})"),
                ("all-utilities", f"Utilities ({len(all_utils)})"),
                ("all-enums", f"Global Enums ({len(all_enums)})"),
                ("all-classes", f"Classes ({len(all_classes):,})"),
            ],
            active_nav="all.html",
            depth=0,
            breadcrumbs=[("godot-blood", "index.html"), ("All Items", None)],
        ),
    )

    aliases = [
        ["B", "String", "GString", "builtin/GString.html"],
        ["C", "Engine", "EngineSingleton", "classes/EngineSingleton.html"],
        ["v", "_ready", "Node.on_ready", "classes/Node.html#virtual-on_ready"],
        ["v", "_process", "Node.on_process", "classes/Node.html#virtual-on_process"],
        ["v", "_physics_process", "Node.on_physics_process", "classes/Node.html#virtual-on_physics_process"],
        ["v", "_input", "Node.on_input", "classes/Node.html#virtual-on_input"],
        ["v", "_enter_tree", "Node.on_enter_tree", "classes/Node.html#virtual-on_enter_tree"],
        ["v", "_exit_tree", "Node.on_exit_tree", "classes/Node.html#virtual-on_exit_tree"],
        ["v", "_draw", "CanvasItem.on_draw", "classes/CanvasItem.html#virtual-on_draw"],
        ["f", "_notification", "Class.notification", "register.html#fn-notification"],
        ["f", "_to_string", "Class.to_string", "register.html#fn-to-string"],
        ["f", "export", "Class.property_hinted", "register.html#fn-property-hinted"],
        ["f", "export_group", "Class.property_group", "register.html#fn-property-group"],
        ["f", "base_mut", "godot.lend", "instance.html#fn-lend-def"],
        ["f", "to_gd", "godot.this", "instance.html#fn-this-def"],
        ["f", "try_cast", "Object.cast", "obj.html#fn-object-cast"],
        ["f", "upcast", "as_<parent>()", "obj.html#upcasting"],
        ["M", "Gd", "obj", "obj.html"],
        ["M", "gdext", "Coming from gdext", "concepts.html#coming-from-gdext"],
        ["M", "linear", "Ownership & linear types", "concepts.html#ownership"],
        ["M", "Basis", "Basis rows vs columns", "builtin/Basis.html"],
        ["k", "null", "godot.NULL", "obj.html#const-null-def"],
    ]

    index_payload = {
        "pages": sorted(search_pages, key=lambda x: (x[1].lower(), x[2])),
        "groups": sorted(search_groups, key=lambda x: (x[0].lower(), x[1])),
        "aliases": aliases,
    }
    index_js = "window.GODOT_BLOOD_INDEX=" + json.dumps(index_payload, separators=(",", ":"), ensure_ascii=True) + ";\n"
    write_file("index.js", index_js)

    verify_site(index_payload)

    elapsed = time.monotonic() - t0
    html_files = list(OUT.rglob("*.html"))
    total_bytes = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
    total_entries = len(search_pages) + sum(len(g[2]) for g in search_groups) + len(aliases)
    print(
        f"docs/: {len(html_files):,} HTML pages, {total_entries:,} search entries, "
        f"{total_bytes / (1024 * 1024):.1f} MB total (index.js {len(index_js) / 1024:.0f} KB), "
        f"verified in {elapsed:.2f}s"
    )


def verify_site(index_payload):
    html_files = sorted(OUT.rglob("*.html"))
    page_ids = {}
    page_hrefs = {}
    stray_tags = []

    for path in html_files:
        rel = path.relative_to(OUT).as_posix()
        text = path.read_text(encoding="utf-8")
        page_ids[rel] = set(ID_RE.findall(text))
        page_hrefs[rel] = HREF_RE.findall(text)
        m = STRAY_BBCODE_RE.search(text)
        if m:
            stray_tags.append((rel, m.group(0)))

    broken = []
    for rel, hrefs in page_hrefs.items():
        base_dir = Path(rel).parent
        for href in hrefs:
            if href.startswith(("http://", "https://", "mailto:", "javascript:")):
                continue
            if href.startswith("#"):
                target_file = rel
                frag = href[1:]
            else:
                parts = href.split("#", 1)
                raw_path = parts[0]
                frag = parts[1] if len(parts) > 1 else None
                resolved = (OUT / base_dir / raw_path).resolve()
                try:
                    target_file = resolved.relative_to(OUT.resolve()).as_posix()
                except ValueError:
                    broken.append((rel, href, "escapes docs/"))
                    continue
            if target_file.endswith((".css", ".js")):
                if not (OUT / target_file).exists():
                    broken.append((rel, href, "missing asset"))
                continue
            if target_file not in page_ids:
                broken.append((rel, href, "missing page"))
            elif frag and frag not in page_ids[target_file]:
                broken.append((rel, href, f"missing anchor #{frag}"))

    def check_index_href(href):
        parts = href.split("#", 1)
        f = parts[0]
        frag = parts[1] if len(parts) > 1 else None
        if f not in page_ids:
            broken.append(("index.js", href, "missing page"))
        elif frag and frag not in page_ids[f]:
            broken.append(("index.js", href, f"missing anchor #{frag}"))

    for _, _, href in index_payload["pages"]:
        check_index_href(href)
    for _, path, members in index_payload["groups"]:
        for _, _, anc in members:
            check_index_href(f"{path}#{anc}")
    for _, _, _, href in index_payload["aliases"]:
        check_index_href(href)

    if stray_tags:
        sample = ", ".join(f"{r}:{t}" for r, t in stray_tags[:10])
        sys.exit(f"Stray BBCode tags found ({len(stray_tags)}): {sample}")
    if broken:
        sample = "\n".join(f"  {src} -> {href} ({why})" for src, href, why in broken[:20])
        sys.exit(f"Broken links found ({len(broken)}):\n{sample}")


def main():
    build_all()


if __name__ == "__main__":
    main()
