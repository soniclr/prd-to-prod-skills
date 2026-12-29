"""按名称或分类安装本库技能。只使用 Python 标准库，不联网、不替换已有目录。"""
import argparse
from collections import Counter
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "skills"
GROUPS = ("doc", "dev", "test", "sdd", "ai", "release", "ops")


def arguments():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--target", choices=("claude", "codex", "both"), required=True)
    subset = cli.add_mutually_exclusive_group()
    subset.add_argument("--skill", action="append", help="完整技能名，可重复指定")
    subset.add_argument("--group", action="append", choices=GROUPS, help="分类，可重复指定")
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="预览，不写入")
    mode.add_argument("--check", action="store_true", help="只核验已安装文件")
    args = cli.parse_args()
    names = sorted(d.name for d in SOURCE.glob("proj-*") if d.is_dir())
    if SOURCE.is_symlink() or not names:
        cli.error("请在含有 skills/ 源码的完整仓库中运行")
    if args.skill:
        unknown = set(args.skill) - set(names)
        if unknown:
            cli.error("没有这些技能 " + ", ".join(sorted(unknown)))
        names = sorted(set(args.skill))
    if args.group:
        names = [n for n in names if n.split("-", 2)[1] in args.group]
        if not names:
            cli.error("所选分类没有技能")
    return args, names


def config_path(env, default):
    path = Path(os.environ.get(env) or Path.home() / default).expanduser()
    if not path.is_absolute():
        raise ValueError(f"{env} 需要使用绝对路径")
    return path / "skills"


def snapshot(folder):
    """忽略本机缓存，保留模板、脚本、参考资料等全部有效文件。"""
    if not folder.is_dir():
        raise ValueError(f"目录不可读或链接失效 {folder}")
    files = {}
    for entry in folder.rglob("*"):
        rel = entry.relative_to(folder)
        if "__pycache__" in rel.parts or entry.name in (".DS_Store", "Thumbs.db"):
            continue
        if entry.is_symlink() or not (entry.is_file() or entry.is_dir()):
            raise ValueError(f"技能内存在链接或特殊文件 {entry}")
        if entry.is_file() and entry.suffix not in (".pyc", ".pyo"):
            files[rel] = entry.read_bytes()
    return files


def source_files(name):
    folder = SOURCE / name
    if not re.fullmatch(r"proj-[a-z0-9]+(?:-[a-z0-9]+)+", name) or folder.is_symlink():
        raise ValueError(f"不支持的源目录 {folder}")
    files = snapshot(folder)
    header = files.get(Path("SKILL.md"), b"").decode("utf-8-sig").splitlines()
    if header[:1] != ["---"] or "---" not in header[1:] or f"name: {name}" not in header[1:header.index("---", 1)]:
        raise ValueError(f"请检查 SKILL.md 与目录名 {name}")
    return files


def plan(target, names):
    codex = Path.home() / ".agents" / "skills"
    claude = config_path("CLAUDE_CONFIG_DIR", ".claude") if target != "codex" else None
    legacy = config_path("CODEX_HOME", ".codex") if target != "claude" else None
    roots = {"codex": [codex], "claude": [claude], "both": [codex, claude]}[target]
    if target == "both" and codex.resolve() == claude.resolve():
        roots = [codex]
    for root in roots:
        if root.resolve().is_relative_to(ROOT) or (os.path.lexists(root) and not root.is_dir()):
            raise ValueError(f"技能目录不可用或位于源仓库内 {root}")
        print(f"目标目录　{root}")
    jobs = []
    for name in names:
        files = source_files(name)
        for root in roots:
            dest = root / name
            state = "待安装"
            if os.path.lexists(dest):
                try:
                    if dest.resolve().is_relative_to(ROOT):
                        state = "冲突（指向源仓库）"
                    else:
                        state = "已一致" if snapshot(dest) == files else "冲突（内容不同）"
                except (ValueError, OSError, RuntimeError):
                    state = "冲突（无效或不可读）"
            if root == codex and os.path.lexists(legacy / name):
                try:
                    if not dest.samefile(legacy / name):
                        state = f"冲突（另有同名项 {legacy / name}）"
                except OSError:
                    state = f"冲突（请检查旧入口 {legacy / name}）"
            link = codex / name if target == "both" and root != codex else None
            jobs.append((dest, state, files, link))
    return jobs


def create(dest, files, link):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if link is not None:
        try:
            dest.symlink_to(link, target_is_directory=True)
            return "新建共享链接"
        except FileExistsError:
            raise
        except (OSError, NotImplementedError):
            print(f"无法建立链接，改用独立副本　{dest.name}")
    # 先独占新目录，已有同名项永不覆盖。最后写入技能入口。
    dest.mkdir()
    for rel in sorted(files, key=lambda key: key == Path("SKILL.md")):
        path = dest / rel
        path.parent.mkdir(exist_ok=True, parents=True)
        with path.open("xb") as stream:
            stream.write(files[rel])
    return "已复制"


def main():
    args, names = arguments()
    jobs = plan(args.target, names)
    print(f"选择 {len(names)} 项技能，共 {len(jobs)} 个目录入口")
    conflicts = [(dest, state) for dest, state, _, _ in jobs if state.startswith("冲突")]
    if conflicts:
        for dest, state in conflicts:
            print(f"{state}　{dest}", file=sys.stderr)
        print("存在冲突，未写入任何技能。请先核对同名项。", file=sys.stderr)
        return 1
    counts = Counter()
    for dest, state, files, link in jobs:
        if state == "待安装" and not (args.dry_run or args.check):
            state = create(dest, files, link)
            if snapshot(dest) != files:
                raise ValueError(f"写入后核验失败 {dest}")
        if state != "已一致":
            print(f"{state}　{dest}")
        counts[state] += 1
    print("　".join(f"{state} {count}" for state, count in counts.items()))
    if args.dry_run:
        print("仅预览，未写入。")
    elif not counts["待安装"]:
        print("所选技能文件核验通过。请在客户端确认技能可见性。")
    return int(args.check and counts["待安装"] > 0)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError) as error:
        sys.exit(f"安装检查中止　{error}。请用 --check 核对已存在的文件。")
