"""检查九套独立阅读稿生成器。完整样稿同版检查需要 Pandoc 3。"""
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest


SKILLS = Path(__file__).resolve().parents[1] / "skills"
DOCS = sorted(SKILLS.glob("proj-doc-*"))
REVIEWS = {
    "proj-doc-feature-prd": "取消预约与候补递补.md",
    "proj-doc-system-prd": "工坊设备预约系统.md",
}


def review_pages(source):
    return [source.with_name(f"{source.stem}-{label}评审版.html") for label in ("标准", "交互")]


def first_scene(markdown):
    return next(line for line in markdown.splitlines()
                if line.count("|") == 9 and re.search(r"\| AC-\d+ \|$", line))


def editions(skill):
    """一份总纲和它的分册必须一同生成，才能检查跨文件引用。"""
    folder = skill / "assets/example"
    if skill.name == "proj-doc-system-design":
        yield [folder / name for name in ("双店进销存系统技术方案.md", "模块与接口.md", "数据与恢复.md", "ADR-001.md")], ["--trace"]
    else:
        for path in sorted(folder.glob("*.md")):
            if path.name != REVIEWS.get(skill.name):
                yield [path], ["--trace"] if skill.name in REVIEWS else []
    if skill.name == "proj-doc-system-prd":
        series = folder / "社区工具借还分册"
        yield [series / name for name in ("总纲.md", "居民借还.md", "管理员查验.md")], ["--trace"]
    if skill.name == "proj-doc-feature-prd":
        yield [skill / "references/好PRD怎么写.md"], []


class Readers(unittest.TestCase):
    def check_headings(self, headings, target):
        html = target.read_text(encoding="utf-8")
        for anchor in re.findall(r'<a id="([^"]+)">', "\n".join(headings)):
            self.assertEqual(html.count(f'id="{anchor}"'), 1, f"{target} · {anchor}")
        tables = sum(".cases" in heading for heading in headings)
        self.assertEqual(html.count('data-cases="true"'), tables)
        if tables:
            self.assertIn("select(rows.length);", html, "场景表应默认显示全部行")

    def test_published_docs(self):
        """总览、指南、练习与手册也应保留可跳转的标题和完整的场景表。"""
        for source in (SKILLS.parent / "docs").rglob("*.md"):
            with self.subTest(source=source):
                markdown = source.read_text(encoding="utf-8")
                headings = re.findall(r"^#{1,6} .+$", markdown, re.M)
                for heading in headings:
                    self.assertNotRegex(heading, r"\s\{[.#][^}]+\}\s*$")
                if source.name in REVIEWS.values():
                    for target in review_pages(source):
                        self.check_headings(headings, target)
                elif source.with_suffix(".html").exists():  # 部分模板和练习素材只有 Markdown。
                    self.check_headings(headings, source.with_suffix(".html"))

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
            if skill.name in REVIEWS:
                src = skill / "assets/example" / REVIEWS[skill.name]
                checked.add(src)
                with self.subTest(path=src):
                    self.review(skill, src, "--check")
                    headings = re.findall(r"^#{1,6} .+$", src.read_text(encoding="utf-8"), re.M)
                    for target in review_pages(src):
                        self.check_headings(headings, target)
            for sources, options in editions(skill):
                with self.subTest(path=sources[0]):
                    command = [sys.executable, "-B", skill / "scripts/render.py", *sources, *options, "--check"]
                    result = subprocess.run(command, capture_output=True, text=True)
                    self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
                    for src in sources:
                        checked.add(src)
                        headings = re.findall(r"^#{1,6} .+$", src.read_text(encoding="utf-8"), re.M)
                        self.check_headings(headings, src.with_suffix(".html"))
            self.assertFalse(set((skill / "assets/example").rglob("*.md")) - checked)

    def review(self, skill, source, *options, error=None):
        command = [sys.executable, "-B", skill / "scripts/review.py", source, "--mode", "both", *options]
        result = subprocess.run(command, cwd=source.parent, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0 if error is None else 1, result.stderr or result.stdout)
        if error is not None:
            self.assertIn(error, result.stderr)

    @unittest.skipUnless(shutil.which("pandoc"), "需要 Pandoc 3")
    def test_review_sync(self):
        """单独复制一个技能。两版共用场景反馈，第二份有手工改动时第一份也不能被覆盖。"""
        for name, example in REVIEWS.items():
            with self.subTest(skill=name), tempfile.TemporaryDirectory() as temp:
                skill = Path(temp) / name
                shutil.copytree(SKILLS / name, skill)
                source = Path(temp) / "独立 评审.md"
                markdown = (skill / "assets/example" / example).read_text(encoding="utf-8")
                scene = first_scene(markdown)
                cells = scene.split("|")
                cells[6] = " 请在东侧窗口领取新凭证。 "
                changed = markdown.replace(scene, "|".join(cells), 1)
                source.write_text(changed, encoding="utf-8")
                self.review(skill, source)
                first, second = review_pages(source)
                self.assertFalse(source.with_suffix(".html").exists())
                for target in (first, second):
                    page = target.read_text(encoding="utf-8")
                    self.assertNotRegex(page, r'\s(?:src|srcset|href)="(?!#)')
                    # 场景工作台和关联需求里的局部原型都要更新，不能只改对照表。
                    self.assertGreaterEqual(page.count(f"<p>{cells[6].strip()}</p>"), 2, target)
                    self.assertIn('<dl class="record">', page)
                    self.assertIn(f'data-replay="0">{cells[1].strip()} ↗', page)
                    self.assertIn('data-topics="', page)
                    self.assertIn(f'href="#{cells[8].strip().lower()}"', page)
                self.assertNotEqual(first.read_bytes(), second.read_bytes())

                source.write_text(markdown, encoding="utf-8")
                before = first.read_bytes(), second.read_bytes()
                self.review(skill, source, "--check", error="需同步")
                self.assertEqual((first.read_bytes(), second.read_bytes()), before)
                second.write_bytes(before[1] + b"<!-- local edit -->")
                hand_edited = second.read_bytes()
                self.review(skill, source, error="手工编辑")
                self.assertEqual((first.read_bytes(), second.read_bytes()), (before[0], hand_edited))

    @unittest.skipUnless(shutil.which("pandoc"), "需要 Pandoc 3")
    def test_invalid_review_inputs(self):
        for name, example in REVIEWS.items():
            skill = SKILLS / name
            original = (skill / "assets/example" / example).read_text(encoding="utf-8")
            scene = first_scene(original)
            unknown = original.replace(scene, re.sub(r"AC-\d+ \|$", "AC-9999 |", scene), 1)
            field = original.split("| 场景名 | 原型字段 |")[1].splitlines()[2]
            orphan = original.replace(field, "| 不存在的场景 | 凭证 | 未生成 | 已生成 |", 1)
            jump = original.split("| 当前场景 | 接着演示 |")[1].splitlines()[2]
            missing = original.replace(jump, "| 不存在的场景 | 无法到达 | 下一步 |", 1)
            external = original + "\n\n[外部资料](https://example.org/)\n"
            for markdown, error in [(unknown, "已有验收编号"), (orphan, "找不到场景"),
                                    (missing, "场景跳转缺少起点或终点"), (external, "只支持指向本文的锚点")]:
                with self.subTest(skill=name, error=error), tempfile.TemporaryDirectory() as temp:
                    source = Path(temp) / example
                    source.write_text(markdown, encoding="utf-8")
                    self.review(skill, source, error=error)
                    self.assertEqual(list(source.parent.iterdir()), [source])


if __name__ == "__main__":
    unittest.main()
