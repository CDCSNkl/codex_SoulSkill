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


def install(home, *, check=False, update=False):
    home = Path(home).expanduser().resolve()
    folder = home / "skills" / "companion"
    agents = home / "AGENTS.md"
    if home == ROOT or ROOT in home.parents:
        raise ValueError("Choose a Codex home outside the repository.")
    for p in (home / "skills", folder, folder / "memory", folder / "references",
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
    if control.exists():
        local = control.read_text(encoding="utf-8")
        if local != (SOURCE / "SKILL.md").read_text(encoding="utf-8"):
            if "name: companion" not in local.splitlines()[:5] or not update:
                raise ValueError("Different SKILL.md found. Review it before using --update.")
            suffix = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
            backup = home / "companion-backups" / suffix / "SKILL.md"
            if home not in backup.resolve().parents:
                raise ValueError("Backup path leaves the Codex home.")
            actions.append((backup, control.read_bytes(), "xb"))
            actions.append((control, (SOURCE / "SKILL.md").read_bytes(), "wb"))
    else:
        actions.append((control, (SOURCE / "SKILL.md").read_bytes(), "xb"))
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
    parser.add_argument("--update", action="store_true", help="Back up and replace a differing companion SKILL.md")
    opts = parser.parse_args()
    try:
        install(opts.home, check=opts.check, update=opts.update)
    except (OSError, ValueError) as exc:
        print(f"Stopped: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
