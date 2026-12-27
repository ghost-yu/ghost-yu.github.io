"""Build an isolated GitHub Pages artifact from the reviewed theme exports and CMS files."""
from __future__ import annotations

import argparse
from html import escape
import json
from pathlib import Path
import re
import shutil
import tempfile
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree as XML

from bs4 import BeautifulSoup
from markdown_it import MarkdownIt

import render_journal
import render_sections
import render_work
import render_share


ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://ghost-yu.github.io"
MEDIA = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif"}
SLOTS = ("platform", "window", "lanterns")
FALLBACKS = {
    "life": ("platform", "window", "lanterns"),
    "share": ("night-route", "paper-tickets", "sound-files", "window-reflections"),
}
MARKDOWN = MarkdownIt("commonmark", {"html": False})


def check(value, message):
    if not value:
        raise ValueError(message)


def settings(root, key):
    path = root / "content" / (key + ".json")
    return json.loads(path.read_text("utf-8-sig"))


def write(file, value):
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(value, "utf-8", newline="\n")


def encoded(value):
    # Keep CMS text inside an inert application/json script element.
    return (json.dumps(value, ensure_ascii=False, separators=(",", ":"))
            .replace("<", r"\u003c").replace(">", r"\u003e").replace("&", r"\u0026"))


def bind(template, kind, payload):
    pattern = r'(<script type="application/json" id="public-' + kind + r'">).*?(</script>)'
    result, count = re.subn(pattern, lambda m: m[1] + encoded(payload) + m[2], template, flags=re.S)
    check(count == 1, f"模板未找到唯一的 public-{kind} 数据节点")
    return result


def copy_media(root, site):
    directory = root / "uploads"
    for file in directory.rglob("*"):
        rel = file.relative_to(directory)
        check(not file.is_symlink() and file.resolve().is_relative_to(directory.resolve()),
              f"请使用本地文件 {rel}")
        if not file.is_file() or file.suffix.lower() not in MEDIA:
            continue
        check(all(not p.startswith(".") for p in rel.parts), f"不能发布隐藏文件 {rel}")
        target = site / "uploads" / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(file, target)


def homepage(root, site, owner):
    editor = settings(root, "home")
    def field(source, key):
        value = source.get(key)
        check(isinstance(value, str) and value.strip(), f"请填写首页字段 {key}")
        return value.strip().replace("{{name}}", owner)

    data = {k: field(editor, k) for k in ("brand", "heading", "intro", "more_heading",
                                          "more_intro", "featured", "featured_label")}
    check(re.fullmatch(r"[A-Za-z0-9-]{1,12}\.[A-Za-z0-9-]{1,8}", data["brand"]), "请填写两段式英文签名")
    check(re.fullmatch(r"/(?:academic|life|work|share)/(?:[a-zA-Z0-9-]+/)*",
                       data["featured"]), "首页快捷链接只能指向一个站内页面")
    if not (site / data["featured"][1:] / "index.html").is_file():
        data["featured"] = "/share/"
    avatar = editor.get("avatar") or "/images/icon/logo.png"
    if avatar != "/images/icon/logo.png":
        avatar = render_journal.media_path(avatar)
        check(avatar.startswith("/uploads/"), "请选择媒体库里的头像")
    check((site / avatar[1:]).is_file(), "首页头像不存在")
    data.update(avatar=avatar, name=owner, title=owner + "的主页 · 虚构示例")
    quotes = [{k: field(item, k) for k in ("hitokoto", "from")} for item in editor["quotes"]]
    check(quotes, "请至少保留一条首页短句")
    write(site / "demo/quotes.json", json.dumps(quotes, ensure_ascii=False, indent=2) + "\n")
    page = site / "index.html"
    template = page.read_text("utf-8").replace("阿澄", escape(owner))
    write(page, bind(template, "home", data))


def desktop(root, site, owner, entries):
    setup = settings(root, "life")
    page = site / "life/index.html"
    template = page.read_text("utf-8").replace("阿澄", escape(owner))
    by_slug = {entry["slug"]: entry for entry in entries}
    notes = {}
    for i, slot in enumerate(SLOTS):
        item = by_slug.get(setup.get(slot)) or entries[i % len(entries)]
        title = item["title"]
        body = BeautifulSoup(MARKDOWN.render(item["original"]), "html.parser")
        paragraphs = [p.get_text(strip=False).strip() for p in body.select("p,li") if not p.find("p")]
        short = (item["tag"] or item["short_title"] or title)[:4]
        photo = render_journal.media_path(item["image"]) if item["image"] else "/life/laptop.gif"
        notes[slot] = dict(title=title, short=short, alt=item["alt"] or title, photo=photo,
                           date=item["stamp"].strftime("%Y.%m.%d"), link=f"/life/{item['slug']}/",
                           paragraphs=[p for p in paragraphs if p])
    latest = dict(date=entries[0]["stamp"].date().isoformat(), link=f"/life/{entries[0]['slug']}/")
    data = dict(name=owner, notes=notes, latest=latest)
    def fallback(match):
        note = notes[match[1]]
        return '<a href="' + note["link"] + '">' + escape(note["title"]) + '</a>'
    template = re.sub(r'<a href="/life/(platform|window|lanterns)/">[^<]*</a>', fallback, template)
    template = template.replace("三张照片和三封便笺。", "从桌面打开一篇日记。")
    write(page, bind(template, "desktop", data))
    sitemap = XML.Element("urlset", {"xmlns": "http://www.sitemaps.org/schemas/sitemap/0.9"})
    routes = [("/life/", entries[0]), ("/life/journal/", entries[0])]
    routes.extend((f"/life/{entry['slug']}/", entry) for entry in entries)
    for route, entry in routes:
        url = XML.SubElement(sitemap, "url")
        XML.SubElement(url, "loc").text = ORIGIN + route
        XML.SubElement(url, "lastmod").text = entry["stamp"].isoformat()
    XML.ElementTree(sitemap).write(site / "life/sitemap.xml", encoding="utf-8", xml_declaration=True)


def keep_bookmarks(site):
    # The original icon bars, academic posts and saved bookmarks point to these sample URLs.
    for area, slugs in FALLBACKS.items():
        index = "/life/journal/" if area == "life" else "/share/"
        for slug in slugs:
            target = site / area / slug / "index.html"
            if not target.exists():
                write(target, '<!doctype html><html lang="zh-CN"><meta charset="utf-8">'
                      f'<meta http-equiv="refresh" content="0;url={index}"><title>返回目录</title>'
                      f'<a href="{index}">返回目录</a></html>\n')


def verify(site):
    """Refuse a broken local link, missing image or incomplete homepage before deployment."""
    for key in ("index.html", "academic/index.html", "life/index.html", "life/journal/index.html",
                "work/index.html", "share/index.html", "share/feed.xml", "sample_video.mp4"):
        check((site / key).is_file(), f"缺少 {key}")
    files = {p.relative_to(site).as_posix() for p in site.rglob("*") if p.is_file()}
    pages = sorted(path for path in files if path.endswith(".html"))
    checked = 0
    for file in pages:
        source = ORIGIN + "/" + file.removesuffix("index.html")
        raw = (site / file).read_text("utf-8")
        doc = BeautifulSoup(raw, "html.parser")
        links = []
        for el in doc.select("[href], [src], [poster], [srcset]"):
            if el.name == "link" and set(el.get("rel", [])) & {"canonical", "alternate", "preconnect", "dns-prefetch"}:
                continue
            links.extend(el.get(key) for key in ("href", "src", "poster") if el.get(key))
            if el.get("srcset"):
                links.extend(v.split()[0] for v in el["srcset"].split(",") if v.strip())
        for value in links:
            if value.startswith(("#", "data:", "mailto:", "tel:", "javascript:", "blob:")):
                continue
            url = urlsplit(urljoin(source, value))
            if url.netloc != urlsplit(ORIGIN).netloc:
                continue
            path = unquote(url.path).lstrip("/")
            check(path in files or path.rstrip("/") + "/index.html" in files or path == "",
                  f"{file} 中的站内链接缺少对应文件 {value}")
            checked += 1
    print(f"Verified {len(pages)} pages, {checked} local references, {len(files)} output files.")


def build(root, destination):
    root, destination = root.resolve(), destination.resolve()
    check(not destination.exists(), f"请选择一个新目录，已存在的目录会保留 {destination}")
    for key in ("docs", "uploads", "content"):
        base = root / key
        check(not base.is_symlink() and all(not f.is_symlink() for f in base.rglob("*")),
              f"{key} 不允许包含符号链接")
        check(not destination.is_relative_to(base), f"输出目录不能放在 {key} 内")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent, prefix=".pages-build-") as temp:
        staging = Path(temp).resolve()
        check(staging.parent == destination.parent, "构建目录有误")
        site = staging / "public"

        def skip_generated(path, names):
            directory = Path(path).relative_to(root / "docs").as_posix()
            if directory == ".":
                # The legacy Toha export remains available as source, not as live pages.
                return {"work"}
            if directory in {"life/" + slug for slug in SLOTS}:
                return {"index.html"}
            if directory == "img":
                return {"optimized"}
            return set()

        shutil.copytree(root / "docs", site, ignore=skip_generated)
        copy_media(root, site)
        owner = settings(root, "academic")["name"].strip()
        titles = render_work.render(root, site, owner)
        render_sections.render(root, site, titles)
        render_share.render(root, site)
        entries = render_journal.render(root, site)
        homepage(root, site, owner)
        desktop(root, site, owner, entries)
        keep_bookmarks(site)
        verify(site)
        site.rename(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "_site", help="A new directory for the result")
    args = parser.parse_args()
    build(ROOT, args.output)
