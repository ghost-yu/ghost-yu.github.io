"""Exercise the CMS export in an isolated directory without editing public content."""
import json
from pathlib import Path
import tempfile
import unittest

import yaml

import render_work as work


class WorkCollection(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.posts = self.root / "content/work"
        self.posts.mkdir(parents=True)
        (self.root / "uploads").mkdir()
        # This test only hashes the local file, the full build decodes real photos.
        (self.root / "uploads/cover.jpg").write_bytes(b"sample")
        work.write_json(self.root / "content/academic.json", {})
        work.write_json(self.root / "content/work.json", {
            "headline": "工作", "intro": "{{name}}\n的工作", "description": "两行\r\n描述",
            "methods": {"title": "方法", "intro": "两行\n导语", "body": "## 起点\n\n从这里开始。"},
        })

    def write(self, name="sample", body="正文", **overrides):
        meta = dict(slug=name, title="测试项目", date="2026-03", role="录音",
                    summary="第一行\n第二行", image="/uploads/cover.jpg", status="in-progress")
        meta.update(overrides)
        source = "---\n" + yaml.safe_dump(meta, allow_unicode=True) + "---\n\n" + body + "\n"
        (self.posts / (name + ".md")).write_text(source, "utf-8")

    def generate(self):
        work.prepare(self.root, work.load(self.root, "小舟"))
        return json.loads((self.root / "sources/work-sea/work-data.json").read_text("utf-8"))

    def room(self, collection, slug="sample"):
        path = self.root / "sources/work-room/src/content" / collection / (slug + ".json")
        return json.loads(path.read_text("utf-8"))

    def test_edit_once_for_both_themes(self):
        self.write(body="![封面](/uploads/cover.jpg)\n\n第一段\n\n| 景 | 声 |\n| --- | --- |\n| 桥 | 雨 |",
                   tags=["桥", "雨", "桥"], gallery=[{"image": "/uploads/cover.jpg"}])
        data = self.generate()
        self.assertEqual(data["intro"], "小舟 的工作")
        self.assertEqual(data["description"], "两行 描述")
        self.assertEqual(data["methods"]["intro"], "两行 导语")
        project = data["projects"][0]
        tape = self.room("cassettes")
        self.assertEqual(tape["title"], project["title"])
        self.assertEqual(tape["tech"], ["桥", "雨"])
        self.assertEqual(len(tape["media"]["gallery"]), 2)
        self.assertIn("<table>", project["html"])
        self.assertEqual(self.room("logbook")["points"]["en"], ["第一行 第二行", "第一段"])
        self.write(title="改过的标题", body="![封面](/uploads/cover.jpg)")
        self.assertEqual(self.generate()["projects"][0]["title"], "改过的标题")
        self.assertEqual(self.room("cassettes")["title"], "改过的标题")
        self.assertEqual(self.room("logbook")["points"]["en"], ["第一行 第二行"])

    def test_order_and_removal(self):
        for year in range(2010, 2023):
            self.write(f"entry-{year}", date=f"{year}-05")
        data = self.generate()
        self.assertEqual(data["projects"][0]["slug"], "entry-2022")
        self.assertFalse(self.room("cassettes", "entry-2011")["boxed"])
        self.assertTrue(self.room("cassettes", "entry-2010")["boxed"])
        (self.posts / "entry-2022.md").unlink()
        self.assertEqual(len(self.generate()["projects"]), 12)
        self.assertFalse(self.room("cassettes", "entry-2010")["boxed"])
        for folder in ["cassettes", "logbook", "certificates"]:
            with self.assertRaises(FileNotFoundError):
                self.room(folder, "entry-2022")

    def test_reject_invalid_fields_and_duplicates(self):
        for fields in (dict(date="2026-15"), dict(slug="../out"), dict(image="/uploads/missing.jpg"),
                       dict(image="/uploads/../cover.jpg"), dict(status="unknown")):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                self.write(**fields)
                work.load(self.root, "小舟")
        self.write()
        self.write("other", slug="sample")
        with self.assertRaisesRegex(ValueError, "重名"):
            work.load(self.root, "小舟")

    def test_markdown_is_only_content(self):
        self.write(body="<b>原文</b>\n\n[回家](/)\n\n## 河岸")
        html = self.generate()["projects"][0]["html"]
        self.assertIn("&lt;b&gt;", html)
        self.assertIn('href="/"', html)
        self.assertIn('id="河岸"', html)
        for body in ("![远端图片](https://example.org/picture.jpg)", "[不合规的链接](//example.org)"):
            with self.subTest(body=body), self.assertRaises(ValueError):
                work.article(self.root, body)


if __name__ == "__main__":
    unittest.main()
