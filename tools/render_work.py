"""Produce two original work themes from a single, strictly data-only CMS collection."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from xml.etree import ElementTree as XML

from bs4 import BeautifulSoup
from markdown_it import MarkdownIt
import yaml

from render_journal import check, link_url, media_path

ORIGIN = "https://ghost-yu.github.io"
MD = MarkdownIt("commonmark", {"html": False}).enable("table")
# Preserve links already in the academic journal, navigation and externally saved bookmarks.
ORIGINAL = {
    "night-bus": "夜班车声音地图",
    "street-corner": "街角录音档案",
    "old-station": "旧站口述史",
    "river-steps": "河岸的十二级台阶",
}
# Erol Çelik's existing cassette shells, in the order used when filling the rug.
COLORS = ("#c8553d", "#7fc8c0", "#f2c14e", "#8e7cc3", "#3d5a80", "#e8a0bf",
          "#4f9d69", "#d4a373", "#6a8caf", "#7a4b2a", "#9aa66b", "#e07a3f")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def text(value, key, limit=240):
    check(isinstance(value, str) and 0 < len(value.strip()) <= limit
          and not re.search(r"[\x00-\x1f\x7f]", value.strip()), f"请检查工作区的 {key}，应为 1–{limit} 字的纯文字")
    return value.strip()


def prose(value, key, limit=640):
    """Pages CMS text fields accept line breaks. Display each as one paragraph."""
    if isinstance(value, str):
        value = re.sub(r"[\r\n]+", " ", value)
    return text(value, key, limit)


def photo(root, path):
    src = media_path(text(path, "图片", 512))
    check(src.startswith("/uploads/") and (root / src[1:]).is_file(),
          f"作品图片不在媒体库中 {src}")
    return src


def article(root, body):
    """CMS Markdown never passes through a JavaScript/MDX compiler."""
    check(isinstance(body, str) and body.strip(), "请填写工作项目正文")
    doc = BeautifulSoup(MD.render(body.strip()), "html.parser")
    for anchor in doc.select("a[href]"):
        link_url(anchor["href"])
    for image in doc.select("img[src]"):
        image["src"] = photo(root, image["src"])
    for heading in doc.select("h2, h3"):
        # Keep the original Toha bookmarks for Chinese headings.
        key = re.sub(r"[^\w-]", "", heading.get_text()).lower()
        if key and not doc.find(id=key):
            heading["id"] = key
    return str(doc)


def project(root, path):
    raw = path.read_text("utf-8-sig")
    check(raw.startswith("---\n") and "\n---\n" in raw, f"请检查 {path.name} 的文档头")
    meta, body = raw[4:].split("\n---\n", 1)
    data = yaml.safe_load(meta)
    check(isinstance(data, dict), f"请检查 {path.name} 的项目资料")
    slug = text(data.get("slug", path.stem), "网址短名", 72)
    check(SLUG.fullmatch(slug) and not re.fullmatch(r"con|prn|aux|nul|index|(?:com|lpt)[1-9]", slug),
          f"项目网址短名无效 {slug}")
    date = text(data.get("date"), "项目年月", 7)
    check(re.fullmatch(r"[0-9]{4}-(?:0[1-9]|1[0-2])", date), f"{slug} 的年月应形如 2026-06")
    title = text(data.get("title"), "标题", 96)
    short = text(data.get("short_title") or title[:6], "磁带短标题", 6)
    role = text(data.get("role"), "分工", 96)
    tags = data.get("tags") or [role]
    check(isinstance(tags, list), f"请检查 {slug} 的标签")
    status = data.get("status") or "done"
    check(status in ("done", "in-progress"), f"请检查 {slug} 的状态")
    cover = photo(root, data.get("image"))
    alt = text(data.get("alt") or title, "封面说明")
    more = data.get("gallery") or []
    check(isinstance(more, list) and all(isinstance(g, dict) for g in more), f"请检查 {slug} 的相册")
    gallery = [dict(image=photo(root, g.get("image")), alt=text(g.get("alt") or title, "图片说明"))
               for g in more]
    return dict(slug=slug, title=title, shortTitle=short, date=date, role=role,
                tags=list(dict.fromkeys(text(t, "标签", 96) for t in tags)), status=status, image=cover, alt=alt,
                gallery=gallery, summary=prose(data.get("summary"), "摘要", 480), html=article(root, body))


def load(root, owner):
    config = json.loads((root / "content/work.json").read_text("utf-8-sig"))
    methods = config["methods"]
    projects = [project(root, p) for p in sorted((root / "content/work").glob("*.md"))]
    projects.sort(key=lambda p: p["date"], reverse=True)
    check(projects, "工作区至少需要一项作品")
    check(len(projects) == len({p["slug"] for p in projects}), "工作区有重名的网址短名")
    def field(v):
        return prose(v, "工作页介绍").replace("{{name}}", owner)

    return dict(name=owner, headline=text(config["headline"], "工作页标题").replace("{{name}}", owner),
                intro=field(config["intro"]),
                description=field(config["description"]), projects=projects,
                methods=dict(title=text(methods["title"], "工作方法标题").replace("{{name}}", owner),
                             intro=field(methods["intro"]),
                             html=article(root, methods["body"])))


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def local(value):
    # Keep both slots of the original Astro schema. The wall switch now chooses a view.
    return {"tr": value, "en": value}


def prepare(root, data):
    """Only generated, ignored inputs go into the two framework directories."""
    write_json(root / "sources/work-sea/work-data.json", data)
    src = root / "sources/work-room/src"
    generated = set()

    def entry(folder, slug, value):
        dest = src / "content" / folder / (slug + ".json")
        write_json(dest, value)
        generated.add(dest)

    def image(path):
        original = root / path[1:]
        content = original.read_bytes()
        name = hashlib.sha256(content).hexdigest()[:20] + original.suffix.lower()
        dest = src / "assets/work" / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists():
            dest.write_bytes(content)
        return "../../assets/work/" + name

    name = data["name"]
    projects = data["projects"]
    academic = json.loads((root / "content/academic.json").read_text("utf-8-sig"))
    portrait = academic.get("portrait")
    portrait = photo(root, portrait) if portrait and portrait.startswith("/uploads/") else projects[0]["image"]
    entry("profile", "profile", [dict(
        id="me", name=name, headline=data["headline"], about=local(data["intro"]),
        photo=image(portrait),
        plans=[dict(**local(p["shortTitle"]), done=p["status"] == "done") for p in projects[:6]])])
    for n, p in enumerate(projects):
        slug = p["slug"]
        doc = BeautifulSoup(p["html"], "html.parser")
        paragraphs = [line for el in doc.select("p, li:not(:has(p)), blockquote:not(:has(p))")
                      if (line := el.get_text(" ", strip=True))]
        gallery = [dict(image=image(g["image"]), alt=local(g["alt"])) for g in [p, *p["gallery"]]]
        entry("cassettes", slug, dict(
            order=n+1, title=p["title"], shortTitle=p["shortTitle"], summary=local(p["summary"]),
            description=local("\n\n".join(paragraphs) or doc.get_text(" ", strip=True) or p["summary"]),
            tech=p["tags"], role=local(p["role"]), date=p["date"], status=p["status"],
            color=COLORS[n % len(COLORS)], boxed=n >= 12, media=dict(gallery=gallery),
            links=dict(demo=f"{ORIGIN}/work/projects/{slug}/")))
        if n < 6:
            entry("certificates", slug, dict(order=n+1, title=local(p["title"]), kind=local(p["tags"][0]),
                  issuer=local(p["alt"]), date=p["date"]+"-01", image=gallery[0]["image"]))
        if n < 4:
            entry("logbook", slug, dict(order=n+1, org=local(p["title"]),
                  short=local(p["shortTitle"][:3]), role=local(p["role"]), place=local(p["tags"][0]),
                  date=p["date"], points=local([p["summary"], *paragraphs[:1]]),
                  photos=gallery[:2], tapes=[slug]))
    # Drop previous generated records when the editor renames or removes a project.
    for folder in ("cassettes", "certificates", "logbook"):
        for old in (src / "content" / folder).glob("*.json"):
            if old not in generated and SLUG.fullmatch(old.stem):
                old.unlink()


def compile_theme(path):
    # Only installed, lockfile-pinned packages participate. No network services at build time.
    env = {key: value for key, value in os.environ.items() if key.upper() in {
        "SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "COMSPEC", "PATH", "PATHEXT", "LANG",
        "TMP", "TEMP", "TMPDIR", "HOME", "USERPROFILE", "LOCALAPPDATA", "APPDATA", "CI"}}
    env.update(ASTRO_TELEMETRY_DISABLED="1", NEXT_TELEMETRY_DISABLED="1", TZ="Asia/Shanghai")
    npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
    check(npm and (path / "node_modules").is_dir(), f"请先安装 {path.name} 的锁定依赖")
    subprocess.run([npm, "run", "build"], cwd=path, env=env, check=True)


def publish(root, site, data):
    room = root / "sources/work-room/dist"
    sea = root / "sources/work-sea/out"
    target = site / "work"
    shutil.copytree(room, target)
    # Keep only the selected static Next routes. Its default 404 does not replace our site's.
    for name in ("_next", "scenes", "credits", "projects", "sea"):
        shutil.copytree(sea / name, target / name)

    projects = {p["slug"]: p for p in data["projects"]}
    room_html = BeautifulSoup((target / "index.html").read_text("utf-8"), "html.parser")
    sea_html = BeautifulSoup((target / "sea/index.html").read_text("utf-8"), "html.parser")
    cards = room_html.select(".cassette[data-slug]")
    check({node["data-slug"] for node in cards} == set(projects) and len(cards) == len(projects),
          "磁带房间与后台项目列表不一致")
    check([a["href"] for a in sea_html.select(".shots a.shot[href]")] ==
          [f"/work/projects/{slug}/" for slug in projects], "海边手记与后台项目列表不一致")
    check(room_html.select_one('a[href="/work/sea/"]') and sea_html.select_one('a[href="/work/?view=room"]'),
          "工作区缺少视图切换链接")
    for slug in projects:
        detail = target / "projects" / slug / "index.html"
        check(detail.is_file() and f"view=room&amp;tape={slug}" in detail.read_text("utf-8"),
              f"手记没有返回对应磁带的入口 {slug}")
    for slug in ORIGINAL.keys() - projects.keys():
        # The other sections may still link to a retired sample when a project is replaced.
        dest = target / "projects" / slug
        dest.mkdir(exist_ok=True)
        (dest / "index.html").write_text(
            '<!doctype html><meta charset="utf-8"><title>工作项目</title>'
            '<meta http-equiv="refresh" content="0;url=/work/sea/"><a href="/work/sea/">浏览项目</a>\n', "utf-8")
    routes = ["/work/", "/work/sea/", "/work/projects/"] + [f"/work/projects/{s}/" for s in projects]
    sitemap = XML.Element("urlset", {"xmlns": "http://www.sitemaps.org/schemas/sitemap/0.9"})
    for route in routes:
        page = XML.SubElement(sitemap, "url")
        XML.SubElement(page, "loc").text = ORIGIN + route
    XML.ElementTree(sitemap).write(target / "sitemap.xml", encoding="utf-8", xml_declaration=True)
    return {title: projects[slug]["title"] for slug, title in ORIGINAL.items() if slug in projects}


def render(root, site, owner):
    data = load(root, owner)
    prepare(root, data)
    compile_theme(root / "sources/work-room")
    compile_theme(root / "sources/work-sea")
    return publish(root, site, data)
