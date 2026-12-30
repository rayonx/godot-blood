import html
import re

BLOOD_KEYWORDS = {
    "as", "break", "bundle", "const", "continue", "defer", "else", "enum", "errdefer",
    "export", "extern", "false", "fn", "for", "if", "impl", "in", "is", "let", "linear",
    "loop", "match", "move", "mut", "namespace", "needs", "priv", "pub", "return",
    "service", "static", "struct", "trait", "true", "type", "use", "view", "where", "while",
}

TOKEN_RE = re.compile(
    r'("(?:\\.|[^"\\])*")'
    r'|(@[A-Za-z_][A-Za-z0-9_]*)'
    r'|\b(r#[A-Za-z_][A-Za-z0-9_]*)\b'
    r'|\b([0-9]+(?:\.[0-9]+)?(?:[iu]8|[iu]16|[iu]32|[iu]64|f32|f64)?|0x[0-9a-fA-F]+)\b'
    r'|\b([A-Z][A-Za-z0-9_]*)\b'
    r'|\b([a-z_][A-Za-z0-9_]*)\b'
)

CODEBLOCKS_RE = re.compile(r'\[codeblocks\](.*?)\[/codeblocks\]', re.DOTALL)
GDSCRIPT_RE = re.compile(r'\[gdscript[^\]]*\](.*?)\[/gdscript\]', re.DOTALL)
CODEBLOCK_RE = re.compile(r'\[codeblock(?:\s+[^\]]*)?\](.*?)\[/codeblock\]', re.DOTALL)
URL_EQ_RE = re.compile(r'\[url=([^\]]+)\](.*?)\[/url\]', re.DOTALL)
URL_PLAIN_RE = re.compile(r'\[url\](.*?)\[/url\]', re.DOTALL)
INLINE_CODE_RE = re.compile(r'\[code\](.*?)\[/code\]', re.DOTALL)
TAG_PAIR_RE = re.compile(r'\[(b|i|u|s|kbd)\](.*?)\[/\1\]', re.DOTALL)
COLOR_RE = re.compile(r'\[color=[^\]]+\](.*?)\[/color\]', re.DOTALL)
CENTER_RE = re.compile(r'\[center\](.*?)\[/center\]', re.DOTALL)
IMG_RE = re.compile(r'\[img[^\]]*\].*?\[/img\]', re.DOTALL)
REF_RE = re.compile(r'\[(method|member|signal|constant|enum|operator|constructor|param|annotation|theme_item)\s+([^\]]+)\]')
SIMPLE_CLASS_RE = re.compile(r'\[(@?[A-Za-z_][A-Za-z0-9_.]*)\]')

GODOT_DOCS_BASE = "https://docs.godotengine.org/en/4.8/classes"


def slug(text):
    return re.sub(r'[^A-Za-z0-9_.-]+', '-', text).strip('-')


def highlight_blood(source, type_links=None, prefix=""):
    out = []
    pos = 0
    for match in TOKEN_RE.finditer(source):
        start, end = match.span()
        if start > pos:
            out.append(html.escape(source[pos:start]))
        s_lit, attr, raw_id, num, upper, lower = match.groups()
        if s_lit is not None:
            out.append(f'<span class="str">{html.escape(s_lit)}</span>')
        elif attr is not None:
            out.append(f'<span class="kw">{html.escape(attr)}</span>')
        elif raw_id is not None:
            out.append(html.escape(raw_id))
        elif num is not None:
            out.append(f'<span class="num">{html.escape(num)}</span>')
        elif upper is not None:
            esc = html.escape(upper)
            if type_links and upper in type_links:
                out.append(f'<a class="ty" href="{prefix}{type_links[upper]}">{esc}</a>')
            else:
                out.append(f'<span class="ty">{esc}</span>')
        elif lower is not None:
            esc = html.escape(lower)
            if lower in BLOOD_KEYWORDS:
                out.append(f'<span class="kw">{esc}</span>')
            else:
                out.append(esc)
        pos = end
    if pos < len(source):
        out.append(html.escape(source[pos:]))
    return "".join(out)


def code_block(source, lang="blood", type_links=None, prefix=""):
    cleaned = source.strip("\n")
    body = highlight_blood(cleaned, type_links=type_links, prefix=prefix) if lang == "blood" else html.escape(cleaned)
    label_text = html.escape(lang) if lang else "code"
    return (
        f'<div class="code-wrap">'
        f'<div class="code-head"><span class="code-lang">{label_text}</span>'
        f'<button class="copy-btn" type="button">Copy</button></div>'
        f'<pre><code>{body}</code></pre></div>'
    )


class Resolver:
    def __init__(self, class_pages, builtin_pages, class_parents, anchors, class_blood_names, builtin_blood_names, renamed_methods=None):
        self.class_pages = class_pages
        self.builtin_pages = builtin_pages
        self.class_parents = class_parents
        self.anchors = anchors
        self.class_blood_names = class_blood_names
        self.builtin_blood_names = builtin_blood_names
        self.renamed_methods = renamed_methods or {}

    def has(self, page, anchor=None):
        if page not in self.anchors:
            return False
        if anchor is None:
            return True
        return anchor in self.anchors[page]

    def owner_page(self, owner):
        if owner in ("@GlobalScope", "GlobalScope", "@GDScript"):
            return "global.html"
        if owner in self.class_pages:
            return self.class_pages[owner]
        if owner in self.builtin_pages:
            return self.builtin_pages[owner]
        return None

    def display_owner(self, owner):
        if owner in self.class_blood_names:
            return self.class_blood_names[owner]
        if owner in self.builtin_blood_names:
            return self.builtin_blood_names[owner]
        return owner

    def resolve_type(self, name):
        if name == "@GlobalScope":
            return "global.html", None, "global"
        if name == "Variant":
            return "builtin/Variant.html", None, "Variant"
        if name in self.class_pages:
            return self.class_pages[name], None, self.class_blood_names[name]
        if name in self.builtin_pages:
            return self.builtin_pages[name], None, self.builtin_blood_names[name]
        return None, None, name

    def candidate_anchors(self, kind, member):
        if kind == "method":
            out = [f"method-{slug(member)}", f"fn-{slug(member)}"]
            if member.startswith("_"):
                out.insert(0, f"virtual-on_{slug(member.lstrip('_'))}")
                out.append(f"virtual-{slug(member)}")
            return out
        if kind == "member":
            return [f"prop-{slug(member)}", f"member-{slug(member)}"]
        if kind == "signal":
            return [f"signal-{slug(member)}"]
        if kind == "constant":
            return [f"const-{slug(member)}", f"enumval-{slug(member)}"]
        if kind == "enum":
            return [f"enum-{slug(member)}"]
        if kind == "operator":
            return [f"op-{slug(member)}"]
        if kind == "constructor":
            return ["constructors"]
        return []

    def resolve_member(self, kind, target, current_owner):
        if "." in target:
            owner, member = target.split(".", 1)
            mapped = self.renamed_methods.get((owner, member), member) if kind == "method" else member
            page = self.owner_page(owner)
            if page:
                for anc in self.candidate_anchors(kind, mapped):
                    if self.has(page, anc):
                        return page, anc, f"{self.display_owner(owner)}.{mapped}"
                if kind == "enum":
                    cand = f"enum-{slug(target)}"
                    if self.has("global.html", cand):
                        return "global.html", cand, target
            if kind == "constant":
                for p in (self.owner_page(current_owner) if current_owner else None, "global.html"):
                    if p:
                        anc = f"enumval-{slug(member)}"
                        if self.has(p, anc):
                            return p, anc, target
            return None, None, target

        owners = []
        if current_owner:
            cur = current_owner
            while cur:
                owners.append(cur)
                cur = self.class_parents.get(cur)
        owners.append("@GlobalScope")
        for owner in owners:
            page = self.owner_page(owner)
            if not page:
                continue
            mapped = self.renamed_methods.get((owner, target), target) if kind == "method" else target
            for anc in self.candidate_anchors(kind, mapped):
                if self.has(page, anc):
                    return page, anc, mapped
        return None, None, target


def render_bbcode(text, resolver, current_owner=None, prefix=""):
    if not text or not text.strip():
        return ""
    blocks = []

    def stash(chunk):
        token = f"@@BLOCK{len(blocks)}@@"
        blocks.append(chunk)
        return token

    def replace_codeblocks(match):
        inner = match.group(1)
        gd = GDSCRIPT_RE.search(inner)
        if not gd:
            return ""
        return "\n\n" + stash(code_block(gd.group(1), lang="gdscript")) + "\n\n"

    def replace_codeblock(match):
        return "\n\n" + stash(code_block(match.group(1), lang="gdscript")) + "\n\n"

    work = text.replace("\r\n", "\n").replace("\r", "\n")
    work = CODEBLOCKS_RE.sub(replace_codeblocks, work)
    work = CODEBLOCK_RE.sub(replace_codeblock, work)
    work = IMG_RE.sub("", work)

    inline_tokens = []

    def stash_inline(chunk):
        token = f"@@INL{len(inline_tokens)}@@"
        inline_tokens.append(chunk)
        return token

    work = INLINE_CODE_RE.sub(lambda m: stash_inline(f"<code>{html.escape(m.group(1))}</code>"), work)
    work = work.replace("[lb]", stash_inline("[")).replace("[rb]", stash_inline("]"))

    def safe_url(raw_url):
        u = raw_url.strip()
        if u.startswith("$DOCS_URL"):
            u = "https://docs.godotengine.org/en/4.8" + u[len("$DOCS_URL"):]
        if u.startswith(("http://", "https://")):
            return u
        return None

    def replace_url_eq(match):
        u = safe_url(match.group(1))
        label = html.escape(match.group(2))
        if u:
            return stash_inline(f'<a href="{html.escape(u, quote=True)}" target="_blank" rel="noopener">{label}</a>')
        return label

    def replace_url_plain(match):
        u = safe_url(match.group(1))
        if u:
            esc = html.escape(u, quote=True)
            return stash_inline(f'<a href="{esc}" target="_blank" rel="noopener">{html.escape(u)}</a>')
        return html.escape(match.group(1))

    work = URL_EQ_RE.sub(replace_url_eq, work)
    work = URL_PLAIN_RE.sub(replace_url_plain, work)

    def replace_ref(match):
        kind, target = match.group(1), match.group(2).strip()
        if kind in ("param", "annotation", "theme_item"):
            return stash_inline(f"<code>{html.escape(target)}</code>")
        page, anc, label = resolver.resolve_member(kind, target, current_owner)
        if page:
            href = f"{prefix}{page}" + (f"#{anc}" if anc else "")
            return stash_inline(f'<a href="{href}"><code>{html.escape(label)}</code></a>')
        return stash_inline(f"<code>{html.escape(target)}</code>")

    work = REF_RE.sub(replace_ref, work)

    def replace_class(match):
        name = match.group(1)
        if name in ("b", "i", "u", "s", "kbd", "br", "center"):
            return match.group(0)
        page, anc, label = resolver.resolve_type(name)
        if page:
            href = f"{prefix}{page}" + (f"#{anc}" if anc else "")
            return stash_inline(f'<a href="{href}"><code>{html.escape(label)}</code></a>')
        return stash_inline(f"<code>{html.escape(name)}</code>")

    work = SIMPLE_CLASS_RE.sub(replace_class, work)

    escaped = html.escape(work)
    for _ in range(3):
        escaped = COLOR_RE.sub(r"\1", escaped)
        escaped = CENTER_RE.sub(r"\1", escaped)
        escaped = TAG_PAIR_RE.sub(
            lambda m: {
                "b": f"<strong>{m.group(2)}</strong>",
                "i": f"<em>{m.group(2)}</em>",
                "u": f"<u>{m.group(2)}</u>",
                "s": f"<s>{m.group(2)}</s>",
                "kbd": f"<kbd>{m.group(2)}</kbd>",
            }[m.group(1)],
            escaped,
        )
    escaped = escaped.replace("[br]", "<br>")
    escaped = re.sub(r'\[/?(?:b|i|u|s|kbd|center|color(?:=[^\]]*)?|url(?:=[^\]]*)?|codeblock[^\]]*|codeblocks|gdscript|csharp)\]', '', escaped)

    for idx, chunk in enumerate(inline_tokens):
        escaped = escaped.replace(f"@@INL{idx}@@", chunk)

    paragraphs = []
    for part in re.split(r'\n\s*\n+', escaped.strip()):
        part = part.strip()
        if not part:
            continue
        if re.fullmatch(r'@@BLOCK\d+@@', part):
            paragraphs.append(part)
        else:
            lines = [ln.strip() for ln in part.split("\n")]
            if all(ln.startswith("- ") for ln in lines) and len(lines) >= 1:
                items = "".join(f"<li>{ln[2:]}</li>" for ln in lines)
                paragraphs.append(f"<ul>{items}</ul>")
            else:
                joined = "<br>\n".join(lines)
                paragraphs.append(f"<p>{joined}</p>")

    result = "\n".join(paragraphs)
    for idx, chunk in enumerate(blocks):
        result = result.replace(f"@@BLOCK{idx}@@", chunk)
    return result


def godot_class_url(godot_name):
    return f"{GODOT_DOCS_BASE}/class_{godot_name.lower()}.html"
