"""Opt-in Codex SessionStart hook. Never open transcripts or personal notes."""
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
from uuid import UUID

HERE = Path(__file__).resolve().parent
FLAGS = HERE / ".compact-sessions"
REMINDER = (
    "仅限已完整启用 companion 且仍允许记忆的日常主对话。开发、已关闭、范围不明时跳过。"
    "保持开场选择，不重载人设和记忆。趁本次压缩后按原笔记规则检查尚未保存的明确约定、"
    "偏好或重要共同经历。有确切增量才核对相关条目并合并，缺失不猜，不翻历史，不记敏感信息，"
    "不打断当前任务。"
)


def flag(session):
    if not isinstance(session, str) or str(UUID(session)) != session:
        raise ValueError("Expected a canonical Codex thread ID")
    if FLAGS.resolve() != FLAGS:
        raise ValueError("Redirected session directory")
    return FLAGS / session


def register(enabled):
    path = flag(os.environ.get("CODEX_THREAD_ID"))
    if enabled:
        # Windows Python 3.13 special-cases 0700, dropping inherited sandbox ACLs.
        FLAGS.mkdir(mode=0o777 if os.name == "nt" else 0o700, exist_ok=True)
        if not path.exists():
            path.touch(exist_ok=False)
    else:
        path.unlink(missing_ok=True)


def callback(event):
    if not isinstance(event, dict) or event.get("hook_event_name") != "SessionStart":
        return
    if event.get("source") != "compact" or event.get("agent_id") or event.get("agent_type"):
        return
    path = flag(event.get("session_id"))
    if path.is_symlink() or not path.is_file() or path.stat().st_size:
        return
    return {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": REMINDER}}


def config():
    args = [sys.executable, "-I", str(HERE / "compact.py")]
    if os.name == "nt":
        if any(c in arg for arg in args for c in "\"'%!&|<>^;$`\r\n"):
            raise ValueError("Use a simple Windows installation path")
        command = subprocess.list2cmdline(args)
    else:
        command = shlex.join(args)
    handler = {"type": "command", "command": command, "timeout": 5}
    return {"hooks": {"SessionStart": [{"matcher": "^compact$", "hooks": [handler]}]}}


if __name__ == "__main__":
    if len(sys.argv) == 1:
        try:
            result = callback(json.load(sys.stdin.buffer))
            if result:
                print(json.dumps(result))
        except (ValueError, OSError, RecursionError):
            pass  # Hooks fail closed and must not interrupt other conversations.
    elif sys.argv[1:] == ["config"]:
        print(json.dumps(config(), indent=2))
    elif sys.argv[1:] in (["on"], ["off"]):
        try:
            register(sys.argv[1] == "on")
        except (ValueError, OSError) as error:
            sys.exit(f"Companion session flag unavailable: {error}")
    else:
        sys.exit("Usage: compact.py [config|on|off]")
