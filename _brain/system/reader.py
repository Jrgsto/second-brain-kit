#!/usr/bin/env python3
"""
Builds a reader for a collection or project: one page to browse and read its pieces.

  python3 _brain/system/reader.py <folder>      build <folder>/reader.html, e.g. inner-journey/authentic-expressions
  python3 _brain/system/reader.py all           build it for every area, project and collection that has something to read

The files stay the only source: the page is rebuilt from them and never edited. Every folder with markdown
files of its own gets a reader. One line in the header of its CLAUDE.md changes that:

  Reader: without sessions, drafts        leave those sub-folders out
  Reader: off                             no reader for this folder

Sub-folders become the groups of the page. The page works without scripts: the list links to each piece.
The Center opens it in a window over the page, at the group or the piece that was clicked.
Folders named mirror, rollups and meetings never get one: the Center shows those on pages of their own.
"""

import datetime
import html
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent          # _brain/system/
BASE = HERE.parent                                      # _brain/
ROOT = BASE.parent
SKIP_FILES = {"CLAUDE.md", "index.md", "before-migration.md", "README.md", "tasks.md"}
NEVER = {"mirror", "rollups", "meetings"}
META = ("Type", "Source", "Tags", "About", "Copied", "Note", "Date", "Author")


def esc(s):
    return html.escape(str(s), quote=True)


def nice(slug):
    s = str(slug).replace("-", " ").replace("_", " ").strip()
    return s[:1].upper() + s[1:]


def inline(s):
    s = esc(s)
    s = re.sub(r"\[([^\]]+)\]\((https://[^\s)]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![*\w])\*([^*\n]+)\*(?![*\w])", r"<i>\1</i>", s)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", s)


BULLET = re.compile(r"^\s*([-*]|\d+\.) ")


def render(body):
    """Markdown as written for reading: line breaks inside a paragraph are kept, as a poem needs them."""
    out = []
    for block in re.split(r"\n\s*\n", body.strip("\n")):
        lines = [l.rstrip() for l in block.split("\n") if l.strip()]
        if not lines:
            continue
        if re.match(r"#{2,6} ", lines[0]):
            out.append(f"<h3>{inline(lines[0].lstrip('#').strip())}</h3>")
            lines = lines[1:]
            if not lines:
                continue
        if all(re.match(r"\s*([-*]|\d+\.) ", l) for l in lines):
            out.append("<ul>" + "".join("<li>" + inline(BULLET.sub("", l)) + "</li>" for l in lines) + "</ul>")
        elif all(l.lstrip().startswith(">") for l in lines):
            out.append("<blockquote>" + "<br>".join(inline(l.lstrip()[1:].strip()) for l in lines) + "</blockquote>")
        elif set(lines[0].strip()) <= set("-*_ ") and len(lines) == 1:
            out.append("<hr>")
        else:
            out.append("<p>" + "<br>".join(inline(l) for l in lines) + "</p>")
    return "".join(out)


def is_bare(path):
    """An HTML file that brings no look of its own, no styles and no scripts: a text written in HTML, such as a session
    made to be pasted into an editor. The reader shows it like any other text and keeps its HTML to copy."""
    if path.suffix.lower() != ".html" or path.name == "reader.html":
        return False
    head = path.read_text(encoding="utf-8", errors="replace")[:200000].lower()
    return not any(x in head for x in ("<style", "<script", 'rel="stylesheet"', "rel=stylesheet", " style="))


def html_piece(path, folder):
    text = path.read_text(encoding="utf-8", errors="replace")
    t = re.search(r"<title>\s*(.*?)\s*</title>", text, re.S | re.I)
    b = re.search(r"<body[^>]*>(.*?)</body>", text, re.S | re.I)
    body = (b.group(1) if b else text).strip()
    # a comment in the head is a note that travels with the file, such as the title and description to enter beside the paste
    note = [" ".join(html.unescape(x).split()) for x in re.findall(r"<!--(.*?)-->", text.split("<body")[0], re.S)]
    rel = path.relative_to(folder)
    return {"title": " ".join(html.unescape(t.group(1)).split()) if t and t.group(1).strip() else nice(path.stem), "meta": {},
            "body": "", "html": body, "notes": [n for n in note if n], "group": group_of(rel), "id": pid(rel), "path": str(rel)}


def piece(path, folder):
    if path.suffix.lower() == ".html":
        return html_piece(path, folder)
    text = path.read_text(encoding="utf-8", errors="replace")
    m = re.match(r"\s*# +(.+)\n", text)
    title = m.group(1).strip() if m else nice(path.stem)
    rest = text[m.end():] if m else text
    meta = {}
    lines = rest.split("\n")
    i = 0
    while i < len(lines) and (not lines[i].strip() or re.match(r"(%s): " % "|".join(META), lines[i])):
        k = re.match(r"(\w+): *(.*)", lines[i])
        if k:
            meta[k.group(1)] = k.group(2).strip()
        i += 1
    rel = path.relative_to(folder)
    return {"title": title, "meta": meta, "body": "\n".join(lines[i:]), "group": group_of(rel), "id": pid(rel), "path": str(rel)}


def group_of(rel):
    return rel.parts[0] if len(rel.parts) > 1 else ""


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def pid(rel):
    """The anchor of a piece, from its path inside the folder."""
    return "p-" + slug(group_of(rel) + "-" + rel.stem)


def gid(group):
    """The anchor of a group."""
    return "g-" + (slug(group) or "pieces")


def option(folder):
    """Whether the folder gets a reader, and which sub-folders it leaves out: (wanted, [left out])."""
    if folder.name.lower() in NEVER:
        return False, []
    head = (folder / "CLAUDE.md").read_text(encoding="utf-8") if (folder / "CLAUDE.md").exists() else ""
    m = re.search(r"^Reader: *(.+)$", head.split("\n## ", 1)[0], re.M)
    if not m:
        return True, []
    v = m.group(1).strip()
    if v.lower() in ("off", "no", "none"):
        return False, []
    w = re.match(r"without +(.+)", v, re.I)
    return True, [x.strip().strip("/").lower() for x in w.group(1).split(",")] if w else []


def files_of(folder):
    """The markdown files a folder's reader shows. A sub-folder with a CLAUDE.md is a project of its own and is left to its own reader."""
    wanted, without = option(folder)
    if not wanted:
        return []
    own = {p.parent.name.lower() for p in folder.glob("*/CLAUDE.md")} | NEVER | set(without)
    out = []
    for p in sorted(list(folder.rglob("*.md")) + [q for q in folder.rglob("*.html") if is_bare(q)]):
        rel = p.relative_to(folder)
        if p.name.lower() in {x.lower() for x in SKIP_FILES} or any(part.startswith((".", "_")) for part in rel.parts):
            continue
        if len(rel.parts) > 1 and rel.parts[0].lower() in own:
            continue
        out.append(p)
    return out


def plan(folder):
    """What the reader of a folder holds, for the Center's links: {"groups": {name: count}, "pieces": {path: anchor}}, or None."""
    files = files_of(folder)
    if not files:
        return None
    groups, pieces = {}, {}
    for p in files:
        rel = p.relative_to(folder)
        groups[group_of(rel)] = groups.get(group_of(rel), 0) + 1
        pieces[str(rel)] = pid(rel)
    return {"groups": groups, "pieces": pieces}


PAGE = """<meta charset="utf-8">
<title>{title}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<style>
:root{{--bg:#f6f4ef;--surface:#fff;--ink:#1f1d1a;--muted:#6b665e;--faint:#9a948a;--line:#e3ded4;--accent:#6750a4;--soft:#efeaf8}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#161513;--surface:#201f1c;--ink:#ece8e1;--muted:#a39d93;--faint:#7d776d;--line:#34312c;--accent:#b9a2e3;--soft:#2c2538;color-scheme:dark}}}}
:root[data-theme="dark"]{{--bg:#161513;--surface:#201f1c;--ink:#ece8e1;--muted:#a39d93;--faint:#7d776d;--line:#34312c;--accent:#b9a2e3;--soft:#2c2538;color-scheme:dark}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,sans-serif}}
a{{color:var(--accent)}}
.wrap{{display:grid;grid-template-columns:minmax(240px,320px) minmax(0,1fr);min-height:100vh}}
.side{{border-right:1px solid var(--line);background:var(--surface);padding-block:22px 40px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:14px;position:sticky;top:0;max-height:100vh;overflow:auto}}
.side h1{{font-size:19px;line-height:1.25;margin:0 0 4px;letter-spacing:-.01em}}
.side .sub{{font-size:12.5px;color:var(--muted);margin:0 0 14px}}
#q{{width:100%;font:inherit;font-size:14px;color:var(--ink);background:var(--bg);border:1px solid var(--line);border-radius:9px;padding:8px 11px;margin-bottom:12px}}
.grp{{margin-bottom:6px}}
.grp > summary{{list-style:none;cursor:pointer;font-size:11.5px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);padding:8px 4px;display:flex;justify-content:space-between}}
.grp > summary::-webkit-details-marker{{display:none}}
.grp > summary span{{font-weight:500;color:var(--faint)}}
.grp a{{display:block;text-decoration:none;color:var(--ink);font-size:14px;padding:5px 8px;border-radius:7px;overflow-wrap:anywhere}}
.grp a:hover{{background:var(--bg)}} .grp a.q-miss{{display:none}}
.main{{padding-block:44px 90px;padding-left:max(24px,env(safe-area-inset-left,0px));padding-right:max(24px,env(safe-area-inset-right,0px));min-width:0}}
.piece,.cover{{max-width:680px;margin:0 auto}}
.piece{{display:none}} .piece:target{{display:block}}
.main:has(.piece:target) .cover{{display:none}}
.kicker{{font-size:11.5px;font-weight:700;letter-spacing:.09em;text-transform:uppercase;color:var(--accent)}}
.piece h2,.cover h2{{font-size:clamp(26px,5vw,36px);line-height:1.15;margin:6px 0 10px;letter-spacing:-.02em;text-wrap:balance}}
.about{{color:var(--muted);margin:0 0 6px}}
.tags{{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 0}} .tags span{{font-size:12px;color:var(--muted);background:var(--soft);border-radius:999px;padding:2px 9px}}
.note{{font-size:13px;color:var(--muted);border-left:3px solid var(--accent);padding-left:10px;margin:12px 0 0}}
.text{{margin-top:28px;font-size:17.5px;line-height:1.75}}
.text p{{margin:0 0 1.15em}} .text h3{{font-size:19px;margin:1.6em 0 .5em}} .text ul{{padding-left:22px;margin:0 0 1.15em}} .text li{{margin-bottom:.35em}}
.text blockquote{{margin:0 0 1.15em;padding-left:14px;border-left:3px solid var(--line);color:var(--muted)}} .text hr{{border:0;border-top:1px solid var(--line);margin:1.6em 0}}
.text h2{{font-size:23px;line-height:1.25;margin:1.7em 0 .5em;letter-spacing:-.01em}} .text h4{{font-size:16.5px;margin:1.4em 0 .4em;color:var(--muted)}}
.text li > p{{margin:0}} .text > :first-child{{margin-top:0}}
.rawbox{{margin-top:18px;padding:14px 16px;border:1px solid var(--line);border-radius:12px;background:var(--surface)}}
.rawbox .copy{{font:inherit;font-size:14px;font-weight:600;color:#fff;background:var(--accent);border:0;border-radius:9px;padding:8px 14px;cursor:pointer;margin:0 14px 0 0}}
.rawbox details{{display:inline-block;vertical-align:middle}} .rawbox details[open]{{display:block;margin-top:10px}} .rawbox summary{{cursor:pointer;font-size:13.5px;color:var(--muted)}}
.rawbox pre{{margin:10px 0 0;font-size:12.5px;line-height:1.5;white-space:pre-wrap;overflow-wrap:anywhere;max-height:360px;overflow:auto;user-select:all}}
.text code{{font-size:.88em;background:var(--soft);padding:1px 5px;border-radius:4px}}
.foot{{display:flex;justify-content:space-between;gap:14px;margin-top:44px;padding-top:16px;border-top:1px solid var(--line);font-size:13.5px}}
.foot a{{text-decoration:none}} .foot .src{{color:var(--faint)}}
.cover p{{color:var(--muted)}} .counts{{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}}
.counts span{{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:8px 14px;font-size:13.5px}} .counts b{{font-size:17px;margin-right:4px}}
.back{{display:none}}
@media (max-width:760px){{
  .wrap{{grid-template-columns:minmax(0,1fr)}}
  .side{{position:static;max-height:none;border-right:0;border-bottom:1px solid var(--line);padding-right:max(16px,env(safe-area-inset-right,0px))}}
  .wrap:has(.piece:target) .side{{display:none}}
  .back{{display:inline-block;font-size:13.5px;text-decoration:none;margin-bottom:18px}}
  .main{{padding-block:26px 70px}} .cover{{display:none}}
}}
</style>
<div class="wrap" id="top">
<nav class="side" aria-label="Contents">
<h1>{title}</h1>
<p class="sub">{count} pieces · built {built}</p>
<input id="q" type="search" placeholder="Search titles" aria-label="Search titles" hidden>
{nav}
</nav>
<main class="main">
<section class="cover"><span class="kicker">Reader</span><h2>{title}</h2><p>{digest}</p><div class="counts">{counts}</div><p>Pick a piece from the list.</p></section>
{pieces}
</main>
</div>
<script>
(function () {{
  function group() {{
    var g = /^#g-/.test(location.hash) && document.getElementById(location.hash.slice(1));
    if (!g) return;
    document.querySelectorAll(".grp").forEach(function (d) {{ d.open = d === g; }});
    g.scrollIntoView();
  }}
  window.addEventListener("hashchange", group); group();
  /* a text written in HTML can be copied as HTML, so it pastes into an editor with its headings and lists */
  document.querySelectorAll(".rawbox .copy").forEach(function (b) {{
    b.hidden = false;
    b.addEventListener("click", function () {{
      var src = b.closest(".piece").querySelector("[data-raw]"), raw = src.innerHTML, done = function () {{ b.textContent = "Copied"; setTimeout(function () {{ b.textContent = "Copy the HTML to paste"; }}, 1600); }};
      function select() {{
        var d = document.createElement("div"); d.contentEditable = "true"; d.style.cssText = "position:fixed;left:-9999px;top:0;all:initial"; d.innerHTML = raw; document.body.appendChild(d);
        var r = document.createRange(); r.selectNodeContents(d); var s = getSelection(); s.removeAllRanges(); s.addRange(r);
        try {{ document.execCommand("copy"); done(); }} catch (e) {{ b.textContent = "Open the HTML below and copy it"; }}
        s.removeAllRanges(); d.remove();
      }}
      try {{
        navigator.clipboard.write([new ClipboardItem({{ "text/html": new Blob([raw], {{ type: "text/html" }}), "text/plain": new Blob([raw], {{ type: "text/plain" }}) }})]).then(done, select);
      }} catch (e) {{ select(); }}
    }});
  }});
  var q = document.getElementById("q"); if (!q) return;
  q.hidden = false;
  q.addEventListener("input", function () {{
    var v = q.value.trim().toLowerCase();
    document.querySelectorAll(".grp a").forEach(function (a) {{ a.classList.toggle("q-miss", !!v && a.dataset.t.indexOf(v) < 0); }});
    document.querySelectorAll(".grp").forEach(function (g) {{ if (v) g.open = true; }});
  }});
}})();
</script>
"""


def build(folder_arg, quiet=False):
    folder = (ROOT / folder_arg).resolve()
    if not folder.is_dir():
        print(f"No such folder: {folder_arg}")
        return 1
    without = option(folder)[1]
    items = [piece(p, folder) for p in files_of(folder)]
    if not items:
        if (folder / "reader.html").exists():
            (folder / "reader.html").unlink()
        if not quiet:
            print(f"{folder_arg}: nothing to read, or its reader is switched off.")
        return 1
    groups = {}
    for it in items:
        groups.setdefault(it["group"], []).append(it)
    order = sorted(groups, key=lambda g: (g == "", -len(groups[g]), g))
    head = (folder / "CLAUDE.md").read_text(encoding="utf-8") if (folder / "CLAUDE.md").exists() else ""
    t = re.match(r"\s*# +(.+)", head)
    title = t.group(1).strip() if t else nice(folder.name)
    d = re.search(r"^## (?:Digest|What goes in)\n+(.+?)(?:\n\n|\n## |\Z)", head, re.M | re.S)
    digest = esc(re.sub(r"`", "", d.group(1).strip())) if d else ""
    flat = [it for g in order for it in sorted(groups[g], key=lambda x: x["title"].lower())]
    nav, out = [], []
    for g in order:
        its = sorted(groups[g], key=lambda x: x["title"].lower())
        nav.append(f'<details class="grp" id="{gid(g)}" open><summary>{esc(nice(g) if g else "Pieces")} <span>{len(its)}</span></summary>'
                   + "".join(f'<a href="#{it["id"]}" data-t="{esc(it["title"].lower())}">{esc(it["title"])}</a>' for it in its) + "</details>")
    for n, it in enumerate(flat):
        m = it["meta"]
        prev_, next_ = (flat[n - 1] if n else None), (flat[n + 1] if n + 1 < len(flat) else None)
        tags = "".join(f"<span>{esc(x)}</span>" for x in re.findall(r"#[^#]+", m.get("Tags", "")) if x.strip("# ").lower() != "none")
        src = m.get("Source", "")
        out.append(
            f'<article class="piece" id="{it["id"]}"><a class="back" href="#top">&larr; All pieces</a>'
            f'<span class="kicker">{esc(m.get("Type") or nice(it["group"]) or "Piece")}</span><h2>{esc(it["title"])}</h2>'
            + (f'<p class="about">{inline(m["About"])}</p>' if m.get("About") else "")
            + (f'<div class="tags">{tags}</div>' if tags else "")
            + (f'<p class="note">{inline(m["Note"])}</p>' if m.get("Note") else "")
            + "".join(f'<p class="note">{esc(x)}</p>' for x in it.get("notes", []))
            + (f'<div class="rawbox"><button class="copy" type="button" hidden>Copy the HTML to paste</button>'
               f'<details><summary>Show the HTML</summary><pre>{esc(it["html"])}</pre></details></div>'
               f'<div class="text" data-raw>{it["html"]}</div>'
               if "html" in it else f'<div class="text">{render(it["body"])}</div>')
            + '<div class="foot">'
            + (f'<a href="#{prev_["id"]}">&larr; {esc(prev_["title"])}</a>' if prev_ else "<span></span>")
            + (f'<a class="src" href="{esc(src)}" target="_blank" rel="noopener">Source</a>' if src.startswith("https://") else "")
            + (f'<a href="#{next_["id"]}">{esc(next_["title"])} &rarr;</a>' if next_ else "<span></span>") + "</div></article>")
    counts = "".join(f"<span><b>{len(groups[g])}</b>{esc((nice(g) if g else 'pieces').lower())}</span>" for g in order)
    page = PAGE.format(title=esc(title), count=len(items), built=datetime.date.today().isoformat(), nav="".join(nav),
                       pieces="".join(out), digest=digest, counts=counts)
    (folder / "reader.html").write_text(page, encoding="utf-8")
    print(f"{folder_arg}/reader.html written: {len(items)} pieces in {len(order)} groups, {len(page) // 1024} KB"
          + (f", without {', '.join(without)}" if without else "") + ".")
    return 0


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    if sys.argv[1] == "all":
        done = 0
        for f in sorted(ROOT.glob("*/CLAUDE.md")) + sorted(ROOT.glob("*/*/CLAUDE.md")):
            if "_brain" in f.parts or f.parts[len(ROOT.parts)].startswith(("_", ".")):
                continue
            if build(str(f.parent.relative_to(ROOT)), quiet=True) == 0:
                done += 1
        print(f"{done} reader{'s' if done != 1 else ''} built.")
        return 0
    return build(sys.argv[1].rstrip("/"))


if __name__ == "__main__":
    sys.exit(main())
