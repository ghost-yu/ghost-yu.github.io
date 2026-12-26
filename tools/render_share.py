# SPDX-License-Identifier: GPL-2.0-or-later
"""Render editable Markdown inside bigfa's real WordPress/Puma 6.1.0 export.

The caller copies the unmodified export into site/share before each build.
Nothing here requires WordPress, a database, Node, a network, or custom CSS.
"""
import json
import math
import re
import uuid
from collections import Counter
from copy import deepcopy
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit
from xml.etree import ElementTree as XML

import yaml
from bs4 import BeautifulSoup
from markdown_it import MarkdownIt


# Captured verbatim from the real WordPress banner setting (Puma inc/base.php:356–359).
# The only substitution allowed in this template is the escaped local image URL.
BANNER_HTML = '<style id="puma-style-inline-css">\n.pHeader{background-image:url(/uploads/puma-banner-template.jpg);}\n/*# sourceURL=puma-style-inline-css */\n</style>'
ZONE = timezone(timedelta(hours=8))
SLUG = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')
RESERVED = {'assets', 'licenses', 'search', 'feed', 'index', 'con', 'prn', 'aux', 'nul'}
CJK = re.compile(r'[\u4e00-\u9fff\u3400-\u4dbf\u3040-\u30ff\uac00-\ud7af]')
MARKDOWN = MarkdownIt('commonmark', {'html': False, 'linkify': False})


def _read(path):
    return path.read_text(encoding='utf-8-sig')


def _local(base, relative):
    """Follow neither input nor output links outside the selected tree."""
    file = base / relative
    file.resolve().relative_to(base.resolve())
    if any(p.is_symlink() for p in [file] + list(file.parents) if p != base and base in p.parents):
        raise ValueError('Unexpected symlink: ' + str(file))
    return file


def _slug(value):
    if not SLUG.fullmatch(value) or value in RESERVED or re.fullmatch(r'(?:com|lpt)\d', value):
        raise ValueError('Invalid share filename, use a-z, 0-9 and hyphens: ' + value)
    return value


def _date(value):
    if isinstance(value, datetime):
        stamp = value
    elif isinstance(value, date):
        stamp = datetime.combine(value, datetime.min.time())
    else:
        stamp = datetime.fromisoformat(str(value).replace('Z', '+00:00'))
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=ZONE)
    return stamp.astimezone(ZONE).replace(microsecond=0)


def _string(value, name):
    if value is None:
        return ''
    if not isinstance(value, str):
        raise ValueError('Expected a text field, got ' + repr(value))
    return value.strip().replace('{{name}}', name)


def _safe_url(url, image=False):
    # The URL is already parsed by Markdown and decoded from HTML entities.
    parsed = urlsplit(url)
    decoded = unquote(url)
    if re.search(r'[\x00-\x1f\x7f\\]', decoded):
        raise ValueError('Invalid address ' + url)
    if not image and parsed.scheme in ('http', 'https') and parsed.hostname:
        return
    if not image and url.startswith('#'):
        return
    path = unquote(parsed.path)
    if (not url.startswith('/') or decoded.startswith('//') or parsed.netloc
            or parsed.scheme or any(s in ('.', '..') for s in path.split('/'))):
        raise ValueError('Use a root-relative link or a full https:// address: ' + url)
    if image and (not path.startswith(('/img/', '/uploads/'))
                  or not re.search(r'\.(?:jpe?g|png|webp|avif|gif)$', path, re.I)
                  or parsed.query or parsed.fragment):
        raise ValueError('Use a local image from /img/ or /uploads/: ' + url)


def _body(markdown, name):
    # Raw HTML is escaped. Replace the nickname only in text nodes, never as markup.
    body = BeautifulSoup(MARKDOWN.render(markdown), 'html.parser')
    for node in list(body.find_all(string=True)):
        if '{{name}}' in node and not node.find_parent(['code', 'pre']):
            node.replace_with(node.replace('{{name}}', name))
    for anchor in body.select('a[href]'):
        _safe_url(anchor['href'])
    for image in body.select('img'):
        _safe_url(image['src'], True)
        image['decoding'] = 'async'
        if image.parent.name != 'a':
            link = body.new_tag('a', href=image['src'])
            link['data-action'] = 'imageZoomIn'
            image.wrap(link)
    for index, heading in enumerate(body.select('h2'), 1):
        heading['id'] = str(index).zfill(2)
    return body


def _post(path, name):
    slug = _slug(path.stem)
    front = re.fullmatch(r'---[ \t]*\n(.*?)\n---[ \t]*\n(.*)', _read(path), re.S)
    if not front:
        raise ValueError('Missing front matter in ' + path.name)
    fields = yaml.safe_load(front[1])
    if not isinstance(fields, dict):
        raise ValueError('Invalid front matter in ' + path.name)
    title = _string(fields.get('title'), name)
    if not title or not front[2].strip():
        raise ValueError('Title and body are required for ' + path.name)
    tags = fields.get('tags') or []
    if not isinstance(tags, list):
        raise ValueError('Tags must be a list for ' + path.name)
    tags = sorted(set(_string(t, name) for t in tags if t and _string(t, name)))
    body = _body(front[2], name)
    plain = body.get_text(' ', strip=True)
    summary = _string(fields.get('summary'), name) or plain[:120]
    description = _string(fields.get('description'), name) or summary
    # Same weights as Puma inc/pack.php puma_get_post_read_time().
    cjk = len(CJK.findall(plain))
    latin = len(re.findall(r"[A-Za-z]+(?:[-'][A-Za-z]+)*", plain))
    minutes = max(1, math.ceil(cjk / 350 + latin / 200 + 0.2 * len(body.select('img'))))
    return dict(slug=slug, url='/share/' + slug + '/', title=title,
                date=_date(fields.get('date')), summary=summary, description=description,
                tags=tags, body=body, minutes=str(minutes) + ' 分钟阅读',
                text=' '.join([title, summary, description] + tags + [plain]))


def _page(raw, settings, title, description):
    page = BeautifulSoup(raw, 'html.parser')
    page.title.string = title + ' – ' + settings['site']
    site = page.select_one('.site-title a')
    site['title'] = site.string = settings['site']
    page.select_one('.site-description').string = settings['subtitle']
    for previous in page.select('#puma-style-inline-css'):
        previous.decompose()
    if settings.get('banner'):
        banner = BeautifulSoup(BANNER_HTML, 'html.parser').style
        banner.string = banner.string.replace('/uploads/puma-banner-template.jpg', settings['banner'])
        page.select_one('#puma-style-css').insert_after(banner)
    meta = page.select_one('meta[name="description"]')
    if meta:
        meta['content'] = description
    return page


def _index(raw, settings, posts):
    page = _page(raw, settings, settings['title'], settings['description'])
    page.select_one('.pArticle--title').string = settings['title']
    body = page.select_one('.pArticle--content')
    back = body.find('a', href='/').parent.extract()
    body.clear()

    def paragraph(text, href=None):
        p = page.new_tag('p')
        if href:
            p.append(page.new_tag('a', href=href))
            p.a.string = text
        else:
            p.string = text
        body.append(p)

    for text in re.split(r'\n\s*\n', settings['intro']):
        if text.strip():
            paragraph(text.strip())
    if posts:
        body.append(page.new_tag('hr'))
        for post in posts:
            paragraph(post['title'], post['url'])
            paragraph(post['summary'])
    body.append(page.new_tag('hr'))
    if settings.get('note'):
        paragraph(settings['note'])
    body.append(back)
    return page


def _timing(section, post):
    stamp = post['date']
    time = section.select_one('time')
    time['datetime'] = stamp.isoformat()
    time.string = '{} 年 {} 月 {} 日'.format(stamp.year, stamp.month, stamp.day)
    section.select_one('.sep').next_sibling.replace_with(' ' + post['minutes'])


def _single(raw, toc_model, settings, name, posts, i, counts):
    post = posts[i]
    page = _page(raw, settings, post['title'], post['description'])
    page.body['class'] = [c for c in page.body['class'] if not c.startswith('postid-')]
    page.select_one('.pArticle--title').string = post['title']
    _timing(page.select_one('.pArticle--meta'), post)
    content = page.select_one('.pArticle--content')
    content.clear()
    headings = post['body'].select('h2')
    if len(headings) >= 2:
        toc = deepcopy(toc_model)
        toc.ul.clear()
        for h in headings:
            li = page.new_tag('li')
            li.append(page.new_tag('a', href='#' + h['id']))
            li.a.string = h.get_text(strip=True)
            toc.ul.append(li)
        content.append(toc)
    for node in list(post['body'].contents):
        content.append(node.extract())

    keywords = page.select_one('.pArticle--tags')
    model = keywords.a.extract()
    keywords.clear()
    for tag in post['tags']:
        a = deepcopy(model)
        a.attrs.pop('data-term-id', None)
        a['href'] = '/share/search/?s=' + quote(tag, safe='')
        a['data-title'] = tag
        a.sup.string = '[{}]'.format(counts[tag])
        a.contents[0].replace_with(tag)
        keywords.append(a)
    if not post['tags']:
        keywords.decompose()
    page.select_one('.pArticle--share .link').string = post['url']
    for cls, pos in [('nav-previous', i + 1), ('nav-next', i - 1)]:
        item = page.select_one('.' + cls)
        if 0 <= pos < len(posts):
            item.a['href'] = posts[pos]['url']
            item.select_one('.post-title').string = posts[pos]['title']
        else:
            item.decompose()
    if len(posts) == 1:
        page.select_one('.post-navigation').decompose()
    page.select_one('.author--name').string = name
    page.select_one('.author--description').string = settings['bio']
    return page


def _search(raw, settings, posts):
    page = _page(raw, settings, '搜索', settings['description'])
    body = page.select_one('.pBlock--list')
    model = body.select_one('.pBlock--item').extract()
    body.clear()
    for post in posts:
        item = deepcopy(model)
        item['data-search-text'] = post['text']
        title = item.select_one('.pBlock--title a')
        title['href'] = post['url']
        title['title'] = title.string = post['title']
        item.select_one('.pBlock--snippet p').string = post['description']
        item.select_one('.pBlock--footer a').string = settings['site']
        _timing(item, post)
        body.append(item)
    return page


def _feed(settings, name, posts):
    feed = XML.Element('feed', {'xmlns': 'http://www.w3.org/2005/Atom', 'xml:lang': 'zh-CN'})

    def identity(url):
        return uuid.uuid5(uuid.NAMESPACE_URL, 'fictional-a-cheng:' + url).urn

    XML.SubElement(feed, 'title').text = settings['site']
    XML.SubElement(feed, 'id').text = identity('/share/')
    XML.SubElement(XML.SubElement(feed, 'author'), 'name').text = name
    XML.SubElement(feed, 'updated').text = posts[0]['date'].isoformat() if posts else '1970-01-01T00:00:00Z'
    XML.SubElement(feed, 'link', href='/share/feed.xml', rel='self')
    XML.SubElement(feed, 'link', href='/share/', rel='alternate')
    for post in posts:
        node = XML.SubElement(feed, 'entry')
        XML.SubElement(node, 'title').text = post['title']
        XML.SubElement(node, 'id').text = identity(post['url'])
        XML.SubElement(node, 'updated').text = post['date'].isoformat()
        XML.SubElement(node, 'link', href=post['url'])
        XML.SubElement(node, 'summary').text = post['description']
    return b'<?xml version="1.0" encoding="utf-8"?>\n' + XML.tostring(feed, encoding='utf-8')


def _html(page):
    return str(page).replace(' viewbox=', ' viewBox=').encode('utf-8')


def render(root: Path, site: Path):
    """Generate only site/share using the clean WP export already copied there."""
    root, site = root.resolve(), site.resolve()
    content = _local(root, 'content')
    source = _local(content, 'share')
    target = _local(site, 'share')
    account = _local(content, 'academic.json')
    profile = json.loads(_read(account)) if account.exists() else {}
    name = _string(profile.get('name'), '') or '阿澄'
    config = json.loads(_read(_local(content, 'share.json')))
    settings = {key: _string(value, name) for key, value in config.items()}
    if not all(settings.get(k) for k in ('site', 'subtitle', 'title', 'intro', 'description', 'bio')):
        raise ValueError('Incomplete share.json')
    if settings.get('banner'):
        url = settings['banner']
        _safe_url(url, True)
        if not url.startswith('/uploads/'):
            raise ValueError('The share banner must be a local /uploads/ image')
        settings['banner'] = quote(unquote(url), safe='/._-')
    if not source.is_dir():
        raise FileNotFoundError(source)
    posts = [_post(_local(source, f.name), name) for f in sorted(source.glob('*.md'))]
    posts.sort(key=lambda item: item['date'], reverse=True)
    counts = Counter(tag for p in posts for tag in p['tags'])
    # Read all templates before writing anything. Optional immutable templates
    # in tools/puma/ also allow incremental runs without recopying the export.
    stored = _local(root, 'tools/puma')
    models = stored if (stored / 'index.html').is_file() else target
    index = _read(_local(models, 'index.html'))
    article = _read(_local(models, 'sound-files/index.html'))
    search = _read(_local(models, 'search/index.html'))
    long_post = BeautifulSoup(_read(_local(models, 'night-route/index.html')), 'html.parser')
    toc = long_post.select_one('.pArticle--toc')
    if not toc or not all('puma-script-js' in s for s in (index, article, search)):
        raise ValueError('Missing original Puma template')
    # Remove only stale single-post files that the preceding Atom feed indexed.
    former = set()
    feed_path = _local(target, 'feed.xml')
    if feed_path.is_file():
        for link in XML.fromstring(feed_path.read_bytes()).findall('{http://www.w3.org/2005/Atom}entry/{http://www.w3.org/2005/Atom}link'):
            route = re.fullmatch(r'/share/([a-z0-9-]+)/', link.get('href', ''))
            if route:
                former.add(_slug(route[1]))
    outputs = {
        'index.html': _html(_index(index, settings, posts)),
        'search/index.html': _html(_search(search, settings, posts)),
        'feed.xml': _feed(settings, name, posts),
    }
    for i, post in enumerate(posts):
        page = _single(article, toc, settings, name, posts, i, counts)
        outputs[post['slug'] + '/index.html'] = _html(page)
    destinations = [(_local(target, key), blob) for key, blob in outputs.items()]
    for path, blob in destinations:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(blob)
    for slug in former - {post['slug'] for post in posts}:
        stale = _local(target, slug + '/index.html')
        if stale.is_file() and 'puma-script-js' in _read(stale):
            stale.unlink()
