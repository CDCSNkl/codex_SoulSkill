"""Install the companion skill locally. Python 3.9+, standard library only."""
import argparse
import os
from pathlib import Path
import sys
from datetime import datetime

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "skills" / "companion"
ROUTE = (ROOT / "route.md").read_text(encoding="utf-8").strip()
NOTES = {
    "memory/CORE.md": "# 长期偏好与共同约定\n",
    "memory/RECENT.md": "# 近期还没聊完的事\n",
}


COMPACT_RULE = """
## Codex 压缩提醒（可选）

仅本主对话首次完整加载后，执行一次 `python -I "<本技能绝对目录>/compact.py" on` 登记。用户停用人设或记忆时，已登记则用同一路径执行 `off`。按平台可用 python3。不得代填线程 ID。开发、仅人设、子代理、临时启用、压缩或恢复时不登记。失败不重试，继续普通笔记规则。收到压缩提醒也不重新选路。
"""


def install(home, *, check=False, update=False, compact=False):
    home = Path(home).expanduser().resolve()
    folder = home / "skills" / "companion"
    agents = home / "AGENTS.md"
    if home == ROOT or ROOT in home.parents:
        raise ValueError("Choose a Codex home outside the repository.")
    adapter = folder / "compact.py"
    for p in (home / "skills", folder, folder / "memory", folder / "references", adapter,
              agents, folder / "SKILL.md", folder / "references/SOUL.md",
              *(folder / name for name in NOTES)):
        if p.is_symlink() or home not in p.resolve().parents:
            raise ValueError(f"Refusing a linked or redirected target: {p}")
    if folder.exists() and not (folder / "SKILL.md").is_file() and any(folder.iterdir()):
        raise ValueError("The destination already contains unrelated files.")
    old = agents.read_bytes() if agents.is_file() else b""
    text = old.decode("utf-8-sig")
    rows = text.splitlines()
    matches = [row for row in rows if "`companion`" in row]
    if matches and matches != [ROUTE]:
        raise ValueError("Custom or duplicate companion route. Compare AGENTS.md with route.md manually.")
    actions = []
    control = folder / "SKILL.md"
    target = (SOURCE / "SKILL.md").read_text(encoding="utf-8")
    if compact or adapter.exists():
        script = (ROOT / "adapters/codex/compact.py").read_bytes()
        if adapter.exists() and adapter.read_bytes() != script:
            raise ValueError("Review and move aside the existing compact.py before upgrading.")
        if not adapter.exists():
            actions.append((adapter, script, "xb"))
        target += COMPACT_RULE
    if control.exists():
        local = control.read_text(encoding="utf-8")
        if local != target:
            if "name: companion" not in local.splitlines()[:5] or not update:
                raise ValueError("Different SKILL.md found. Review it before using --update.")
            suffix = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
            backup = home / "companion-backups" / suffix / "SKILL.md"
            if home not in backup.resolve().parents:
                raise ValueError("Backup path leaves the Codex home.")
            actions.append((backup, control.read_bytes(), "xb"))
            actions.append((control, target.encode(), "wb"))
    else:
        actions.append((control, target.encode(), "xb"))
    soul = folder / "references" / "SOUL.md"
    if not soul.exists():
        actions.append((soul, (SOURCE / "references/SOUL.md").read_bytes(), "xb"))
    for name, heading in NOTES.items():
        if not (folder / name).exists():
            actions.append((folder / name, heading.encode(), "xb"))
    if not matches:
        nl = "\r\n" if b"\r\n" in old else "\n"
        prefix = nl + nl if old else ""
        actions.append((agents, (prefix + "## Companion" + nl + nl + ROUTE + nl).encode(), "ab"))
    for path, data, mode in actions:
        if path.is_dir():
            raise ValueError(f"Expected file, found directory: {path}")
    for path, data, mode in actions:
        print(("Would change: " if check else "Writing: ") + str(path))
        if check:
            continue
        # Create under the actual parent to inherit the user's normal ACLs.
        path.parent.mkdir(parents=True, exist_ok=True)
        if path == agents and (agents.read_bytes() if agents.exists() else b"") != old:
            raise ValueError("AGENTS.md changed during installation. Please retry.")
        with path.open(mode) as stream:
            stream.write(data)
    if not actions:
        print("Already configured. No changes.")
    return len(actions)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", default=os.environ.get("CODEX_HOME") or str(Path.home() / ".codex"),
                        help="Codex home directory, outside this Git checkout")
    parser.add_argument("--check", action="store_true", help="Preview actions without writing")
    parser.add_argument("--compact", action="store_true", help="Install the opt-in Codex adapter only. Configure and trust the hook separately.")
    parser.add_argument("--update", action="store_true", help="Back up and replace a differing companion SKILL.md")
    opts = parser.parse_args()
    try:
        install(opts.home, check=opts.check, update=opts.update, compact=opts.compact)
    except (OSError, ValueError) as exc:
        print(f"Stopped: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
