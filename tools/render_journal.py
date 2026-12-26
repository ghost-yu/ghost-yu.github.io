"""Compile CMS Markdown entries using Obsidian Digital Garden in a temporary tree."""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from html import escape, unescape
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.parse import quote, unquote, urlsplit

from bs4 import BeautifulSoup
from markdown_it import MarkdownIt
import yaml


INDEX = "散步日记"
TZ = timezone(timedelta(hours=8))
HOME = "/life/journal/"
FOOTER = "[主页](/) · [学术简历](/academic/) · [生活](/life/) · [工作](/work/) · [分享](/share/) · "
RESERVED = {"journal", "index", "404", "assets", "static", "vendor", "licenses", "scss", "ts",
            "fontsource", "constructor", "con", "prn", "aux", "nul"}
SAMPLES = {"platform", "window", "lanterns"}
MD = MarkdownIt("commonmark", {"html": True})
# The garden enables markdown-it-attrs, embeds, wiki links and fenced diagram
# plugins. Only the generator, never the editor, emits garden-specific syntax.
REJECT = re.compile(r"[{}<\x00-\x08\x0b\x0c\x0e-\x1f]|\[\[|\]\]|%%|(?im:^[ \t]*(?:\x60{3}|~{3}))")
FIELDS = ("title", "subtitle", "short_title", "description", "link_title", "tag", "lead",
          "image", "alt", "credit", "credit_url", "license", "license_url")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def plain(value, name):
    check(isinstance(value, str), f"{name} 请填写文字")
    value = value.strip()
    check(not REJECT.search(unescape(value)) and not re.search(r'[\r\n\[\]|>\\\x60]', value),
          f"{name} 仅支持单行纯文字")
    return value


def parse_date(value):
    if isinstance(value, date):
        value = value.isoformat()
    check(isinstance(value, str), "缺少日记时间 date")
    stamp = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    return (stamp if stamp.tzinfo else stamp.replace(tzinfo=TZ)).astimezone(TZ)


def link_url(value, *, external_only=False):
    parts = urlsplit(value)
    check(not re.search(r'[\s<>"\\\x00-\x1f]', value) and not value.startswith("//"),
          f"链接格式有误 {value!r}")
    if parts.scheme.lower() == "https" and parts.hostname and not parts.username and not parts.password:
        return value
    check(not external_only and not parts.scheme and not parts.netloc and value.startswith(("/", "#"))
          and not unquote(parts.path).lower().endswith((".md", ".markdown")),
          "链接请使用 https:// 或站内绝对路径")
    return value


def media_path(value):
    """Only static image paths are accepted. Never ask a build worker to fetch a URL."""
    path = unquote(value)
    parts = path.split("/")
    check(len(parts) >= 3 and parts[0] == "" and parts[1] in {"uploads", "img"} and
          all(s not in {"", ".", ".."} and re.fullmatch(r"[\w .()-]+", s) for s in parts[2:])
          and Path(path).suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".avif", ".gif"},
          f"请用媒体库里的图片，收到 {value!r}")
    return path


def entry_body(text, covers, lead):
    text = text.strip()
    check(text and not REJECT.search(unescape(text)), "正文不能为空，也不能包含 HTML、嵌入或模板语法")
    tokens = MD.parse(text)
    lines = text.splitlines()
    first_paragraph = None
    section = 0
    for idx, token in enumerate(tokens):
        check(token.type not in {"fence", "code_block", "html_block"}, "日记不支持代码块或 HTML")
        if token.type == "paragraph_open" and token.level == 0 and first_paragraph is None:
            first_paragraph = token.map
        if token.type == "heading_open":
            section += 1
            raw = tokens[idx + 1]
            check(token.level == 0 and all(k.type == "text" for k in raw.children),
                  "小标题请用普通文字")
            label = plain(raw.content, "小标题")
            check(label, "小标题不能为空")
            # Upstream references.njk handles ASCII hashes only. Its own slugifier
            # uses an existing date/number and deduplicates repeats in a document.
            if not re.search("[A-Za-z0-9]", label):
                label = f"{section:02d} · {label}"
            lines[token.map[0]] = "## " + label
            for pos in range(token.map[0] + 1, token.map[1]):
                lines[pos] = ""
        for child in token.children or []:
            check(child.type not in {"html_inline", "code_inline"}, "请移除 HTML 和行内代码")
            if child.type == "link_open":
                link_url(child.attrGet("href") or "")
            if child.type == "image":
                path = media_path(child.attrGet("src") or "")
                check('"' not in unescape(child.content) and not child.attrGet("title"),
                      "图片说明请用纯文字和中文引号")
                covers.add(path)
    check(first_paragraph is not None, "日记至少需要一段正文")
    start, stop = first_paragraph
    if lead:
        lines[start] = lead + lines[start]
    return lines, stop


def read_entry(file):
    raw = file.read_text(encoding="utf-8-sig")
    check(raw.startswith("---\n") and "\n---\n" in raw, "缺少 YAML 文档头")
    head, body = raw[4:].split("\n---\n", 1)
    data = yaml.safe_load(head)
    check(isinstance(data, dict), "文档头需要键值对")
    slug = str(data.get("slug", file.stem))
    check(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) and len(slug) <= 80
          and slug not in RESERVED and not re.fullmatch(r"(?:com|lpt)[1-9]", slug),
          "网址短名应为小写英文、数字和短横线，且不能使用保留路径")
    stamp = parse_date(data.get("date"))
    entry = {key: plain(data.get(key) or "", key) for key in FIELDS}
    check(entry["title"], "请填写日记标题")
    check(not entry["tag"] or re.fullmatch(r"[\w-]+", entry["tag"]), "每篇日记请填写一个标签词")
    check(isinstance(data.get("fictional", False), bool), "fictional 必须为布尔值")
    for key in ("credit", "license"):
        if entry[key + "_url"]:
            check(entry[key], "请补充" + key)
            link_url(entry[key + "_url"], external_only=True)
    pictures = set()
    lines, split = entry_body(body, pictures, entry["lead"])
    if entry["image"]:
        path = media_path(entry["image"])
        pictures.add(path)
        alt = entry["alt"] or entry["title"]
        check('"' not in unescape(alt), "照片说明请使用中文引号")
        address = quote(path, safe="/-_.~")
        lines[split:split] = ["", f"![{alt}]({address})", ""]
    entry.update(slug=slug, year=str(stamp.year), day=stamp.strftime("%m.%d"), stamp=stamp,
                 fictional=data.get("fictional", False), pictures=pictures,
                 body="\n".join(lines).strip(), original=body)
    return entry


def wiki(item, label=None):
    return f"[[{item['year']} 年/{item['slug']}|{label or item['title']}]]"


def emit(file, slug, title, item, description, blocks):
    meta = {"title": title, "permalink": f"/life/{slug}/", "date": item["stamp"].date().isoformat(),
            "updated": item["stamp"].isoformat(), "dg-path": f"{item['year']}/{slug}",
            "metatags": {"description": escape(description, quote=True)}}
    head = yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=10000)
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text("---\n" + head + "---\n\n" + "\n\n".join(filter(None, blocks)) + "\n",
                    encoding="utf-8", newline="\n")


def credit(item, name):
    text, url = item[name], item[name + "_url"]
    if url:
        text = f"[{text}]({url.replace('(', '%28').replace(')', '%29')})"
    return ("配图 " if name == "credit" and text else "") + text


def write_notes(garden, entries, owner):
    notes = garden / "src/site/notes"
    newest = entries[0]
    is_demo = (all(e["fictional"] for e in entries) and
               {e["slug"] for e in entries} == SAMPLES and
               {e["title"] for e in entries} == {"站台上的两声“哎”", "请把灯再开一下", "风扇摇到左边的时候"})
    tags = list(dict.fromkeys(e["tag"] for e in entries if e["tag"]))
    if is_demo:
        tags.append("录音")
    opening = "#散步日记" + "".join(" #" + t for t in tags[:4])
    if len(entries) > 1:
        second = entries[1]
        label = second["day"] + " " + (second["link_title"] or second["title"])
        opening += "  \nPrevious: " + wiki(second, label)
    else:
        opening += "  \nRead: " + wiki(newest)
    hub, credits, navigation = [opening], [], {}
    common_license = {credit(e, "license") for e in entries if e["pictures"]}
    shared_license = next(iter(common_license)) if len(common_license) == 1 else ""
    for i, entry in enumerate(entries):
        title = entry["title"]
        heading = entry["day"] + " " + (entry["short_title"] or title)
        hub.extend([("# " if i == 0 else "## ") + heading, entry["body"]])
        older = "Previous: " + wiki(entries[i + 1]) if i + 1 < len(entries) else f"Index: [[{INDEX}|{INDEX}]]"
        label = "#散步日记" + (" #" + entry["tag"] if entry["tag"] else "")
        blocks = [label + "  \n" + older, "# " + heading, entry["body"]]
        author, terms = credit(entry, "credit"), credit(entry, "license")
        if author or terms:
            blocks += ["---", " · ".join(filter(None, [author, terms]))]
        if i:
            blocks.append("Next: " + wiki(entries[i - 1]))
        if entry["fictional"]:
            blocks.append(f"{owner}和故事均为虚构。")
        blocks.append(FOOTER + f"[[{INDEX}|日记本]]")
        full = title + (" · " + entry["subtitle"] if entry["subtitle"] else "")
        emit(notes / (entry["year"] + " 年") / (entry["slug"] + ".md"),
             entry["slug"], full, entry, entry["description"] or title, blocks)
        credits.append("　·　".join(filter(None, [wiki(entry, f"《{title}》"), author,
                                                  "" if shared_license else terms])))
        navigation.setdefault("/" + entry["year"], []).append(entry["slug"])
    for order in navigation.values():
        order.reverse()
    navigation["/" + newest["year"]].insert(-1, "journal")
    (garden / "src/site/_data/navigationOrder.json").write_text(
        json.dumps(navigation, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    count = sum(len(e["pictures"]) for e in entries)
    caption = f"{count} 张照片的出处" if is_demo and count else f"{len(entries)} 篇日记"
    hub += ["## " + caption, *credits]
    notice = f"{owner}和日记里的故事均为虚构。" if all(e["fictional"] for e in entries) else ""
    if not notice and any(e["fictional"] for e in entries):
        notice = "标注为虚构的日记是示例故事。"
    if shared_license:
        notice += f"照片按 {shared_license} 使用。"
    hub.extend([notice, FOOTER + "[日记本](/life/journal/)"])
    title = "天黑以后的散步日记：站台、馒头铺和老街的红灯笼" if is_demo else "散步日记"
    desc = f"天黑以后，带着相机去听街上的声音。{owner}的三篇虚构日记。" if is_demo else "按时间连读散步日记。"
    emit(notes / f"{INDEX}.md", "journal", title, newest, desc, hub)

def inside(base, relative):
    path = base / relative
    check(path.resolve().is_relative_to(base.resolve()), f"路径越界 {relative!r}")
    return path


def stage_photos(root, site, garden, entries):
    """Use the same file in the public tree and in the garden's image pipeline."""
    media = garden / "src/site"
    for value in sorted(set().union(*(e["pictures"] for e in entries))):
        rel = value[1:]
        source = inside(media, rel)
        public = inside(site, rel)
        if not public.is_file():
            candidates = [inside(root, rel), inside(root / "content", rel)]
            if value.startswith("/img/"):
                candidates.append(source)
            original = next((p for p in candidates if p.is_file()), None)
            check(original is not None, f"图片文件不存在 {value}")
            public.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(original, public)
        source.parent.mkdir(parents=True, exist_ok=True)
        if not source.exists() or source.read_bytes() != public.read_bytes():
            shutil.copyfile(public, source)


def build(garden, brand):
    settings = garden / "garden.env"
    check(settings.is_file(), "缺少 sources/journal/garden.env")
    # Only allow the site's public configuration into the build process.
    env = {k: v for k, v in os.environ.items() if k.upper() in {
        "SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "COMSPEC", "PATH", "PATHEXT", "LANG",
        "TMP", "TEMP", "TMPDIR", "HOME", "USERPROFILE", "LOCALAPPDATA", "APPDATA"}}
    for line in settings.read_text(encoding="utf-8-sig").splitlines():
        if line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            check(re.fullmatch(r"(?:dg[A-Za-z]+|(?:UI|SITE|SHOW|NOTE|STYLE|USE|BASE)_[A-Z_]+|"
                               r"THEME|TIMESTAMP_FORMAT|DATE_FORMAT|LOGO_HEIGHT)", key),
                  f"不支持的日记配置项 {key}")
            env[key] = value
    env.update(SITE_NAME_HEADER=brand, ELEVENTY_ENV="prod", TZ="Asia/Shanghai",
               UV_THREADPOOL_SIZE="1", SHARP_CONCURRENCY="1")
    # npm ci is run beforehand. Use its pinned CLI, without npx or network theme fetching.
    cli = garden.parent / "node_modules/@11ty/eleventy/cmd.cjs"
    subprocess.run(["node", str(cli)], cwd=garden, env=env, check=True)


def localize(raw, deps, years, optimized):
    # The two site-name links, persistent state and full-text index belong to the
    # journal. URLs and state keys are the only changes to stock garden HTML.
    html = raw.replace('href="/" style=', 'href="/life/journal/" style=')
    html = html.replace('fetch("/searchIndex.json', 'fetch("/life/journal/searchIndex.json')
    check('/life/journal/searchIndex.json' in html, "日记搜索链接与模板不匹配")
    for year in years:
        old = f"$persist(false).as(&quot;{year}&quot;)"
        check(old in html, f"未找到 {year} 年文件夹")
        html = html.replace(old, f"$persist(true).as(&quot;journal-{year}&quot;)")
    for remote, local in deps.items():
        html = html.replace(remote, local)
    doc = BeautifulSoup(html, "html.parser")
    ids = [t.get("id", "") for t in doc.select("main h1, main h2, main h3")]
    check(ids and len(ids) == len(set(ids)) and all(re.fullmatch(r"[a-z0-9-]+", i) for i in ids),
          "日记标题锚点有冲突，请为小标题添加数字编号")
    check(not doc.select('script[src^="http"],link[rel=stylesheet][href^="http"],img[src^="http"]'),
          "日记仍有非本地的静态资源")
    check(not doc.select("main script,main iframe,main embed,main object,main form,main style"),
          "日记正文含不支持的嵌入内容")
    check(not any(attr.lower().startswith("on") for tag in doc.select("main *") for attr in tag.attrs),
          "日记正文含事件属性")
    check(doc.select_one('link[href="/styles/_theme.b4bb5c54.css"]'), "缺少 iB Writer 样式")
    for source in doc.select("main picture source[srcset]"):
        path = source["srcset"]
        check(re.fullmatch(r"/img/optimized/[A-Za-z0-9_-]+\.(?:jpe?g|webp)", path),
              "图片生成路径不符合预期")
        optimized.add(path[1:])
    return html


def render(root: Path, site: Path):
    """Keep installed node_modules in the parent, isolate all generated notes and assets."""
    root, site = Path(root).resolve(), Path(site).resolve()
    source = inside(root, "sources/journal")
    with tempfile.TemporaryDirectory(prefix=".render-", dir=source) as temp:
        garden = Path(temp).resolve()
        check(garden.parent == source.resolve(), "日记构建目录异常")
        for item in (".eleventy.js", ".eleventyignore", "package.json", "plugin-info.json", "garden.env"):
            shutil.copyfile(source / item, garden / item)
        shutil.copytree(source / "src", garden / "src")
        return _render(root, site, garden)


def _render(root, site, garden):
    owner = plain(json.loads((root / "content/academic.json").read_text("utf-8-sig"))["name"], "全站昵称")
    brand = plain(json.loads((root / "content/life.json").read_text("utf-8-sig"))["brand"], "日记本站名")
    check(brand and '"' not in brand, "日记本站名请使用普通文字")
    directory = inside(root, "content/journal")
    deps = json.loads((root / "tools/journal-deps.json").read_text(encoding="utf-8-sig"))
    for local in deps.values():
        check(local.startswith(HOME + "vendor/") and inside(site, local[1:]).is_file(),
              "日记依赖未就绪 " + local)
    entries, slugs = [], set()
    for file in sorted(directory.glob("*.md")):
        check(not file.is_symlink(), "日记不能引用符号链接")
        try:
            entry = read_entry(file)
            check(entry["slug"] not in slugs, "网址短名重复")
        except (TypeError, ValueError, yaml.YAMLError) as exc:
            raise ValueError(f"content/journal/{file.name} 读取失败，{exc}") from exc
        entries.append(entry)
        slugs.add(entry["slug"])
    check(entries, "日记本至少保留一篇日记")
    entries.sort(key=lambda item: item["stamp"], reverse=True)
    stage_photos(root, site, garden, entries)
    write_notes(garden, entries, owner)
    build(garden, brand)
    dist = garden / "dist"
    years = {entry["year"] for entry in entries}
    pages, optimized = {}, set()
    for slug in ["journal", *(entry["slug"] for entry in entries)]:
        rel = f"life/{slug}/index.html"
        pages[rel] = localize((dist / rel).read_text(encoding="utf-8"), deps, years, optimized)
    results = json.loads((dist / "searchIndex.json").read_text(encoding="utf-8"))
    results = [entry for entry in results if entry["url"] != HOME]
    check(len(results) == len(slugs) and {entry["url"] for entry in results} ==
          {f"/life/{slug}/" for slug in slugs}, "日记搜索索引与文章不一致")
    pages["life/journal/searchIndex.json"] = json.dumps(results, ensure_ascii=False, indent=2)
    for rel, data in pages.items():
        output = inside(site, rel)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(data, encoding="utf-8", newline="\n")
    # A reused local build directory may still contain derivatives of deleted
    # images. Publish only sizes referenced by the current set of pages.
    for rel in sorted(optimized):
        output = inside(site, rel)
        output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(inside(dist, rel), output)
    return entries
