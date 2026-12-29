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
        skills = {p.name: files(p) for p in (self.repo / "skills").glob("proj-*")}
        self.assertEqual(len(skills), 39)
        shutil.rmtree(self.repo)
        for folder in (self.codex, self.claude):
            self.assertEqual({p.name for p in folder.glob("proj-*")}, set(skills))
            for name, expected in skills.items():
                self.assertEqual(files(folder / name), expected, name)
        for link in self.claude.glob("proj-*"):
            if link.is_symlink():
                self.assertEqual(link.resolve(), (self.codex / link.name).resolve())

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
        self.install("codex", "--skill", ONE, "--check", ok=False)
        self.install("codex", "--skill", ONE, ok=False)
        self.assertEqual(edited.read_text(encoding="utf-8"), "本机自定义版本")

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
