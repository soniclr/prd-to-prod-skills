"""黑盒安装测试。所有安装目标和仓库副本都在临时目录中。"""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
ONE = "proj-doc-intake"
NOTICES = ("LICENSE", "LICENSE-CC-BY-4.0.txt", "ATTRIBUTION.md")


def files(folder):
    return {f.relative_to(folder): f.read_bytes() for f in folder.rglob("*") if f.is_file()}


class InstallTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name) / "临时 用户"
        self.home.mkdir()
        self.codex = self.home / ".agents" / "skills"
        self.claude = self.home / ".claude" / "skills"
        self.antigravity = self.home / ".gemini" / "config" / "skills"
        self.repo = Path(temp.name) / "技能 仓库"
        for name in ("scripts", "skills"):
            shutil.copytree(ROOT / name, self.repo / name, ignore=shutil.ignore_patterns("__pycache__"))

    def install(self, target, *args, ok=True):
        env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home))
        for key in ("CODEX_HOME", "CLAUDE_CONFIG_DIR"):
            env.pop(key, None)
        result = subprocess.run(
            [sys.executable, "-B", "scripts/install.py", "--target", target, *args],
            cwd=self.repo, env=env, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode == 0, ok, result.stdout + result.stderr)

    def test_all_and_repeat(self):
        self.install("both", "--dry-run")
        self.install("both", "--check", ok=False)
        self.assertEqual(list(self.home.iterdir()), [])
        self.install("both")
        before = {p: p.lstat().st_mtime_ns for p in self.home.rglob("*")}
        self.install("both")
        self.install("both", "--check")
        self.assertEqual(before, {p: p.lstat().st_mtime_ns for p in self.home.rglob("*")})

        # 清除临时仓库，检测指向下载目录的失效链接。
        skills = {p.parent.name: files(p.parent) for p in (self.repo / "skills").glob("*/SKILL.md")}
        self.assertEqual(len(skills), 40)
        self.assertFalse(self.antigravity.exists())
        shutil.rmtree(self.repo)
        for folder in (self.codex, self.claude):
            self.assertEqual({p.name for p in folder.iterdir()}, set(skills))
            for name, expected in skills.items():
                self.assertEqual(files(folder / name), expected, name)
        for link in self.claude.iterdir():
            if link.is_symlink():
                self.assertEqual(link.resolve(), (self.codex / link.name).resolve())

    def test_monthly_plan(self):
        name = "monthly-work-plan"
        self.install("all", "--skill", name, "--dry-run")
        self.assertFalse(list(self.home.iterdir()))
        self.install("all", "--group", "plan")
        self.install("all", "--skill", name, "--check")
        expected = files(self.repo / "skills" / name)
        shutil.rmtree(self.repo)
        for root in (self.codex, self.claude, self.antigravity):
            self.assertEqual(list(root.iterdir()), [root / name])
            skill = root / name
            self.assertEqual(files(skill), expected)
            if skill.is_symlink():
                self.assertTrue(skill.samefile(self.codex / name))
            subprocess.run([sys.executable, "-B", skill / "scripts/render.py",
                            skill / "assets/example.md", "--check"], check=True, capture_output=True)

    def test_antigravity_conflict_blocks_all(self):
        self.install("antigravity", "--skill", "monthly-work-plan")
        self.assertFalse(self.codex.exists())
        self.assertFalse(self.claude.exists())
        (self.antigravity / "monthly-work-plan" / "SKILL.md").write_text("个人修改", encoding="utf-8")
        before = files(self.home)
        self.install("all", "--skill", "monthly-work-plan", ok=False)
        self.assertEqual(files(self.home), before)

    def test_legacy_upgrade_only_adds_notices(self):
        # 模拟旧版两个客户端共享完整安装，Windows 无链接权限时同样覆盖独立副本。
        self.install("both")
        for root in (self.codex, self.claude):
            for skill in root.iterdir():
                if not skill.is_symlink():
                    for name in NOTICES:
                        (skill / name).unlink(missing_ok=True)
        before = {p: p.stat().st_mtime_ns for p in self.home.rglob("*") if p.is_file()}
        self.install("both", "--dry-run")
        self.install("both", "--check", ok=False)
        self.assertFalse(list(self.home.rglob("LICENSE")))
        self.install("both")
        self.install("both", "--check")
        for root in (self.codex, self.claude):
            for source in (self.repo / "skills").iterdir():
                if not (source / "SKILL.md").is_file():
                    continue
                self.assertTrue((root / source.name / "LICENSE").is_file())
                self.assertEqual(files(root / source.name), files(source))
        self.assertEqual(before, {p: p.stat().st_mtime_ns for p in before})
        complete = {p: p.lstat().st_mtime_ns for p in self.home.rglob("*")}
        self.install("both")
        self.assertEqual(complete, {p: p.lstat().st_mtime_ns for p in self.home.rglob("*")})

    def test_partial_backfill_and_conflicts(self):
        self.install("both", "--skill", ONE)
        installed = self.codex / ONE
        license_file = installed / "LICENSE"
        attribution = installed / "ATTRIBUTION.md"
        attribution.unlink()
        license_file.write_text("已修改的许可", encoding="utf-8")
        before = files(self.home)
        self.install("both", ok=False)
        self.assertEqual(files(self.home), before)
        shutil.copyfile(self.repo / "skills" / ONE / "LICENSE", license_file)
        if (self.claude / ONE).is_symlink():
            self.install("claude", "--skill", ONE)
        else:
            self.install("codex", "--skill", ONE)
        self.assertEqual(files(installed), files(self.repo / "skills" / ONE))

    def test_do_not_patch_external_link(self):
        other = self.home / "unrelated" / ONE
        shutil.copytree(self.repo / "skills" / ONE, other, ignore=shutil.ignore_patterns(*NOTICES))
        self.claude.mkdir(parents=True)
        try:
            (self.claude / ONE).symlink_to(other, target_is_directory=True)
        except (NotImplementedError, OSError):
            self.skipTest("当前环境无法创建目录符号链接")
        self.install("both", "--skill", ONE, ok=False)
        self.assertFalse(self.codex.exists())
        self.assertFalse((other / "LICENSE").exists())

    def test_untrusted_parent_link_blocks_batch(self):
        other = self.home / "unrelated"
        other.mkdir()
        self.claude.parent.mkdir(parents=True)
        try:
            self.claude.symlink_to(other, target_is_directory=True)
        except (NotImplementedError, OSError):
            self.skipTest("当前环境无法创建目录符号链接")
        self.install("both", "--skill", ONE, ok=False)
        self.assertFalse(self.codex.exists())
        self.assertEqual(list(other.iterdir()), [])

    def test_group_and_single_client(self):
        self.install("codex", "--group", "doc")
        self.assertEqual(len(list(self.codex.glob("proj-doc-*"))), 9)
        self.assertFalse(self.claude.exists())
        self.install("codex", "--group", "doc", "--group", "ai")
        self.assertEqual(len(list(self.codex.glob("proj-*"))), 13)

    def test_selected_skills(self):
        self.install("claude", "--skill", ONE)
        self.assertEqual(list(self.claude.glob("proj-*")), [self.claude / ONE])
        self.assertTrue((self.claude / ONE / "SKILL.md").is_file())
        self.install("claude", "--skill", ONE, "--skill", "proj-dev-fix")
        self.assertEqual(len(list(self.claude.glob("proj-*"))), 2)
        self.assertFalse(self.codex.exists())

    def test_unknown_selection(self):
        self.install("codex", "--skill", "proj-not-found", ok=False)
        self.install("claude", "--group", "unknown", ok=False)
        self.assertFalse(list(self.home.rglob("SKILL.md")))

    def test_local_edits_preserved(self):
        self.install("codex", "--skill", ONE)
        edited = self.codex / ONE / "SKILL.md"
        edited.write_text("本机自定义版本", encoding="utf-8")
        (edited.parent / "LICENSE").unlink()
        self.install("codex", "--skill", ONE, "--check", ok=False)
        self.install("codex", "--skill", ONE, ok=False)
        self.assertEqual(edited.read_text(encoding="utf-8"), "本机自定义版本")
        self.assertFalse((edited.parent / "LICENSE").exists())

    def test_broken_link_preserved(self):
        self.claude.mkdir(parents=True)
        link = self.claude / ONE
        missing = self.home / "不存在的目录"
        try:
            link.symlink_to(missing, target_is_directory=True)
        except (NotImplementedError, OSError):
            self.skipTest("当前环境无法创建目录符号链接")
        self.install("claude", "--skill", ONE, ok=False)
        self.assertEqual(link.readlink(), missing)
        self.assertFalse(missing.exists())


if __name__ == "__main__":
    unittest.main()
