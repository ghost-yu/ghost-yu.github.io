"""Populate the existing academic and work templates without serializing the DOM.

Call render(repo_root, staging_site) on a fresh copy of the static site.  The
only editorial inputs are content/academic.json and content/work.json.
"""
import json
import re
from html import escape
from pathlib import Path

from bs4 import BeautifulSoup


PROJECTS = ("night-bus", "street-corner", "old-station", "river-steps")
PORTRAIT = "/academic/assets/img/platform.jpg"
ACADEMIC = {
    "name": "阿澄",
    "institution": "听屿大学",
    "degree": "人文地理学硕士",
    "interests": "城市声景、声音地理与步行研究",
    "portrait": PORTRAIT,
    "portrait_alt": "platform.jpg",
    "photo_credit": "Tom Grünbauer / Unsplash",
    "opening": "看不见站牌时，乘客怎么知道车到哪儿了？我研究城市声景和声音地理，常带着录音机走街串巷，跟人一起走一段他们每天都走的路。",
    "story": "有一回我在末班车上打盹，听见两声很短的金属撞击，睁眼一看，果然到了鱼市。后来我跟车录了三个晚上，只有那一次，摊贩正好在车门旁边摞铁筐。",
    "project_note": "我把七站的声音按日期排在一起。最近我又回到老街，想弄明白下雨时，人们为什么隔着几间铺子就知道该转弯了。",
    "cv_summary": "我用沿途录音和步行访谈，研究人们怎样借助声音辨认地点、记住路线。",
}


def _read(path, parent):
    if parent.resolve() not in path.resolve().parents or path.is_symlink():
        raise ValueError(f"不允许越过目录或使用符号链接：{path.name}")
    return path.read_bytes().decode("utf-8")


def _validate(data, expected, path):
    if isinstance(expected, dict):
        if not isinstance(data, dict) or data.keys() != expected.keys():
            raise ValueError(f"{path} 的字段与模板不符，请检查是否有遗漏或多余的字段。")
        for key, value in expected.items():
            _validate(data[key], value, f"{path}.{key}")
        return
    if not isinstance(data, str) or not data.strip() or len(data) > 12000:
        raise ValueError(f"{path} 需要填写非空纯文本。")
    if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\ud800-\udfff]", data):
        raise ValueError(f"{path} 含无效字符。")
    if path.endswith(".date") and not re.fullmatch(r"[0-9]{4}\.(?:0[1-9]|1[0-2])", data):
        raise ValueError(f"{path} 应使用 2026.06 这样的年月。")


def _portrait(url):
    if url == PORTRAIT:
        return
    if not re.fullmatch(r"/uploads/(?:[\w-][\w. -]*/)*[\w-][\w. -]*\.(?i:png|jpe?g|webp|gif|avif)", url):
        raise ValueError("头像仅可使用默认图片或 /uploads/ 下的本地图片。")
    if ".." in url or any(part.endswith((" ", ".")) for part in url.split("/")):
        raise ValueError("头像地址含不允许的路径片段。")


def _body(soup):
    """Extract editable leaf text in order. Retain links and fixed table markup."""
    counts, fields = {}, {}
    for item in soup.select(".docs-prose h2, .docs-prose p, .docs-prose li, .docs-prose th, .docs-prose td"):
        if item.find(True):
            continue
        kind = {"h2": "heading", "p": "paragraph", "li": "point",
                "th": "column", "td": "cell"}[item.name]
        counts[kind] = counts.get(kind, 0) + 1
        fields[f"{kind}_{counts[kind]}"] = item.get_text(strip=True)
    if not fields:
        raise ValueError("找不到原工作页正文。")
    return fields


def _work_defaults(pages):
    """The deployed templates are the source of the original working copy."""
    page = BeautifulSoup(pages["work/index.html"], "html.parser")
    methods = BeautifulSoup(pages["work/projects/index.html"], "html.parser")
    initial = {
        "headline": page.select_one(".hero-title").get_text(strip=True),
        "intro": page.select_one(".hero-summary").get_text(strip=True),
        "description": page.select_one("meta[name=description]")["content"],
        "methods": {
            "title": methods.select_one("main h1").get_text(strip=True),
            "intro": methods.select_one("main article > p").get_text(strip=True),
            "body": _body(methods),
        },
        "projects": {},
    }
    for slug in PROJECTS:
        link = page.select_one(f'.project-title a[href="/work/projects/{slug}/"]')
        card = link.find_parent("article")
        detail = BeautifulSoup(pages[f"work/projects/{slug}/index.html"], "html.parser")
        item = {
            "title": link.get_text(strip=True),
            "role": card.select_one(".project-meta").get_text(" ", strip=True).split(" · ")[0],
            "date": card.select_one(".project-meta .mono").get_text(strip=True),
            "summary": card.select_one(".project-summary").get_text(strip=True),
            "body": _body(detail),
        }
        if detail.select_one("main h1").get_text(strip=True) != item["title"]:
            raise ValueError(f"项目卡片与详情模板不一致：{slug}")
        initial["projects"][slug.replace("-", "_")] = item
    return initial


def _subtitle(item):
    year, month = item["date"].split(".")
    return f"{year} 年 {int(month)} 月 · {item['role']} · 虚构示例"


def _profile(academic):
    return f" · {academic['institution']} · {academic['degree']}（虚构示例）"


def _summary(academic):
    return f"{academic['cv_summary']}研究方向为{academic['interests']}。"


def _description(academic, cv=False):
    research = "" if cv else f"研究方向为{academic['interests']}。"
    return f"{academic['name']}的学术简历。{research}人物、院校与研究成果均为虚构示例。"


def _personal(text, name):
    return name + text[2:] if text.startswith("阿澄的") else text


def _rewrite(raw, changes):
    """Apply disjoint literal replacements once, never revisit any editor input."""
    edits = {old: new for old, new in changes.items() if old != new}
    if not edits:
        return raw
    pattern = re.compile("|".join(re.escape(s) for s in sorted(edits, key=len, reverse=True)))
    # Never bind CMS data into scripts, style sheets or HTML comments.
    pieces = re.split(r"(<script\b[^>]*>.*?</script\s*>|<style\b[^>]*>.*?</style\s*>|<!--.*?-->)",
                      raw, flags=re.I | re.S)
    for i in range(0, len(pieces), 2):
        pieces[i] = pattern.sub(lambda m: edits[m.group()], pieces[i])
    return "".join(pieces)


def _visible(edits, old, new):
    """Only replace a complete text node, leaving link targets and section IDs alone."""
    if old != new:
        edits[">" + escape(old, quote=False) + "<"] = ">" + escape(new) + "<"


def _meta(edits, old, new):
    if old != new:
        edits['content="' + escape(old) + '"'] = 'content="' + escape(new) + '"'


def _academic_page(raw, key, a, titles):
    old = ACADEMIC
    name = escape(a["name"])
    # Keep article authors, BibTeX, publication metadata and the PDF independent.
    edits = {
        '<span class="font-weight-bold">阿澄</span>':
            f'<span class="font-weight-bold">{name}</span>',
        '<title> 阿澄 </title>': f'<title> {name} </title>',
        ' | 阿澄 </title>': f' | {name} </title>',
        '© Copyright 2026 阿澄 .': f'© Copyright 2026 {name} .',
        '<h2>阿澄的散步笔记</h2>': f'<h2>{name}的散步笔记</h2>',
    }
    for path in re.findall(r'<a\b[^>]*?\bhref="https://ghost-yu\.github\.io(/[^"]*)"', raw):
        edits[f'href="https://ghost-yu.github.io{path}"'] = f'href="{path}"'
    _meta(edits, "阿澄 ", a["name"] + " ")
    _meta(edits, "城市声景, 声音地理, 步行研究",
          ", ".join(x.strip() for x in re.split("[、,，与]", a["interests"]) if x.strip()))
    for cv in (True, False):
        _meta(edits, _description(old, cv), _description(a, cv))
    for before, after in titles.items():
        _visible(edits, before, after)
    if key == "academic/index.html":
        for k in ("opening", "story", "photo_credit"):
            _visible(edits, old[k], a[k])
        _visible(edits, _profile(old), _profile(a))
        _visible(edits, "里，" + old["project_note"], "里，" + a["project_note"])
        if a["portrait"] != PORTRAIT:
            # A webp <source> takes priority over the fallback img in modern browsers.
            portrait = escape(a["portrait"])
            raw = re.sub(r'<source class="responsive-img-srcset" srcset="/academic/assets/img/platform-[^>]+>',
                         "", raw, count=1)
            raw = raw.replace("</source></picture>", "</picture>", 1)
            edits['src="/academic/assets/img/platform.jpg?v=01e7299664314061e11881a964ff2722"'] = f'src="{portrait}"'
        edits['alt="platform.jpg"'] = f'alt="{escape(a["portrait_alt"])}"'
    elif key == "academic/cv/index.html":
        edits['<td class="p-1 pl-2 font-weight-light">阿澄</td>'] = (
            f'<td class="p-1 pl-2 font-weight-light">{name}</td>')
        _visible(edits, old["degree"], a["degree"])
        _visible(edits, " " + old["degree"] + " ", " " + a["degree"] + " ")
        edits[">听屿大学</h6>"] = f'>{escape(a["institution"])}</h6>'
        _visible(edits, _summary(old) + " ", _summary(a) + " ")
        _visible(edits, _description(old, True), _description(a, True))
    return _rewrite(raw, edits)


def _work_page(raw, key, old, work, name, titles):
    edits = {}
    collection = name + "的工作集"
    _visible(edits, "阿澄 · 工作", name + " · 工作")
    _visible(edits, "阿澄的工作集", collection)
    _meta(edits, "阿澄的工作集", collection)
    for before, after in titles.items():
        _visible(edits, before, after)
    if key == "work/index.html":
        _visible(edits, old["headline"], work["headline"])
        _visible(edits, old["intro"], _personal(work["intro"], name))
        _meta(edits, old["description"], _personal(work["description"], name))
        for slug, before in old["projects"].items():
            after = work["projects"][slug]
            _visible(edits, before["summary"], after["summary"])
            _visible(edits, before["date"], after["date"])
            edits[">" + before["role"] + " &#183; <"] = ">" + escape(after["role"]) + " &#183; <"
    else:
        if key == "work/projects/index.html":
            before, after = old["methods"], work["methods"]
            prev, lead = before["intro"], _personal(after["intro"], name)
        else:
            slug = key.split("/")[2].replace("-", "_")
            before, after = old["projects"][slug], work["projects"][slug]
            prev, lead = _subtitle(before), _subtitle(after)
        _visible(edits, before["title"], after["title"])
        _visible(edits, before["title"] + " · 阿澄的工作集", after["title"] + " · " + collection)
        _meta(edits, before["title"], after["title"])
        _visible(edits, prev, lead)
        _meta(edits, prev, lead)
        for field, text in before["body"].items():
            _visible(edits, text, after["body"][field])
    return _rewrite(raw, edits)


def render(root: Path, site: Path):
    """Apply edits to a freshly staged site. Validate both files before writing."""
    root, site = Path(root).resolve(), Path(site).resolve()
    academic = json.loads(_read(root / "content/academic.json", root))
    work = json.loads(_read(root / "content/work.json", root))
    _validate(academic, ACADEMIC, "academic")
    _portrait(academic["portrait"])
    # Keep al-folio's responsive sources while the media library copy is still identical.
    if academic["portrait"] == "/uploads/platform.jpg":
        current = site / "uploads/platform.jpg"
        if current.is_file() and current.read_bytes() == (site / PORTRAIT[1:]).read_bytes():
            academic["portrait"] = PORTRAIT
    paths = sorted((site / "academic").rglob("index.html"))
    paths += [site / "work/index.html", site / "work/projects/index.html"]
    paths += [site / "work/projects" / slug / "index.html" for slug in PROJECTS]
    pages = {p.relative_to(site).as_posix(): _read(p, site) for p in paths}
    if not {"academic/index.html", "academic/cv/index.html"} <= pages.keys():
        raise ValueError("缺少学术主页或 CV 模板。")
    old = _work_defaults(pages)
    _validate(work, old, "work")
    titles = {item["title"]: work["projects"][key]["title"]
              for key, item in old["projects"].items()}
    results = {}
    for path, raw in pages.items():
        if path.startswith("academic/"):
            result = _academic_page(raw, path, academic, titles)
        else:
            result = _work_page(raw, path, old, work, academic["name"], titles)
        if result != raw:
            results[path] = result.encode("utf-8")
    for path, content in results.items():
        (site / path).write_bytes(content)
