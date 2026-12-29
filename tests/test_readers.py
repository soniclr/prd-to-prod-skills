"""检查九套独立阅读稿生成器。完整样稿同版检查需要 Pandoc 3。"""
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import unittest


SKILLS = Path(__file__).resolve().parents[1] / "skills"
DOCS = sorted(SKILLS.glob("proj-doc-*"))


def editions(skill):
    """一份总纲和它的分册必须一同生成，才能检查跨文件引用。"""
    folder = skill / "assets/example"
    if skill.name == "proj-doc-system-design":
        yield [folder / name for name in ("双店进销存系统技术方案.md", "模块与接口.md", "数据与恢复.md", "ADR-001.md")], ["--trace"]
    else:
        for path in sorted(folder.glob("*.md")):
            trace = skill.name in ("proj-doc-feature-prd", "proj-doc-system-prd")
            yield [path], ["--trace"] if trace else []
    if skill.name == "proj-doc-system-prd":
        series = folder / "社区工具借还分册"
        yield [series / name for name in ("总纲.md", "居民借还.md", "管理员查验.md")], ["--trace"]
    if skill.name == "proj-doc-feature-prd":
        yield [skill / "references/好PRD怎么写.md"], []


class Readers(unittest.TestCase):
    def test_published_docs(self):
        """总览、指南、练习与手册也应保留可跳转的标题和完整的场景表。"""
        for source in (SKILLS.parent / "docs").rglob("*.md"):
            with self.subTest(source=source):
                markdown = source.read_text(encoding="utf-8")
                headings = re.findall(r"^#{1,6} .+$", markdown, re.M)
                for heading in headings:
                    self.assertNotRegex(heading, r"\s\{[.#][^}]+\}\s*$")
                target = source.with_suffix(".html")
                if not target.exists():  # 只提供 Markdown 的模板和练习素材。
                    continue
                html = target.read_text(encoding="utf-8")
                for anchor in re.findall(r'<a id="([^"]+)">', "\n".join(headings)):
                    self.assertEqual(html.count(f'id="{anchor}"'), 1, anchor)
                tables = sum(".cases" in heading for heading in headings)
                self.assertEqual(html.count('data-cases="true"'), tables)
                if tables:
                    self.assertTrue("select(rows.length);" in html, "场景表应默认显示全部行")

    def test_headings(self):
        modern = '### 先看异常 <a id="risk"></a><!-- .quick .cases data-nav="异常场景" -->\n'
        legacy = '### 先看异常 {#risk .quick .cases data-nav="异常场景"}\n'
        for skill in DOCS:
            with self.subTest(skill=skill.name):
                convert = runpy.run_path(str(skill / "scripts/render.py"))["heading_attributes"]
                self.assertEqual(convert(modern), legacy)
                self.assertEqual(convert('## 标题 <a id="go"></a>'), "## 标题 {#go}")
                for keep in [legacy, "普通段落 " + modern, "````md\n```\n" + modern + "````\n",
                             "~~~\n" + modern + "~~~\n", modern.replace(".quick", "onclick=unsafe")]:
                    self.assertEqual(convert(keep), keep)
                for path in (skill / "assets").rglob("*.md"):
                    source = path.read_text(encoding="utf-8")
                    self.assertNotRegex(source, r"(?m)^#+ .*\{(?:#|\.)", path)
                    self.assertNotRegex(convert(source), r'(?m)^#+ .*<a id=', path)

    @unittest.skipUnless(shutil.which("pandoc"), "需要 Pandoc 3")
    def test_examples(self):
        for skill in DOCS:
            checked = set()
            for sources, options in editions(skill):
                with self.subTest(path=sources[0]):
                    command = [sys.executable, "-B", skill / "scripts/render.py", *sources, *options, "--check"]
                    result = subprocess.run(command, capture_output=True, text=True)
                    self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
                    for src in sources:
                        checked.add(src)
                        page = src.with_suffix(".html").read_text(encoding="utf-8")
                        for anchor in re.findall(r'^#+ .*<a id="([^"]+)">', src.read_text(encoding="utf-8"), re.M):
                            self.assertIn(f'id="{anchor}"', page, f"{src} 缺少锚点 {anchor}")
            self.assertFalse(set((skill / "assets/example").rglob("*.md")) - checked)


if __name__ == "__main__":
    unittest.main()
