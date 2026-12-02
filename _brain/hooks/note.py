#!/usr/bin/env python3
"""
Session-note hook. Claude Code runs it when a chat starts and each time Claude finishes
answering in a chat on this brain (see .claude/settings.json).

  note.py start   on a computer, fetches the latest files from GitHub; then prints this chat's
                  note path, which Claude Code adds to the chat
  note.py stop    rebuilds the board and the Center when the turn changed files, and asks once
                  per turn for the note when the chat has something to file

It never blocks twice in a row, never runs during setup (the root CLAUDE.md still
says "Not set up yet") and never during a scheduled agent (a file _brain/.running-<name>).
"""

import datetime
import glob
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INBOX = os.path.join(ROOT, "_brain", "inbox")
MIN_USER_MESSAGES = 3          # a chat this long has probably said something worth keeping


def read_input():
    try:
        return json.load(sys.stdin)
    except Exception:
        return {}


def not_set_up():
    try:
        with open(os.path.join(ROOT, "CLAUDE.md"), encoding="utf-8") as f:
            return "Not set up yet" in f.read()
    except OSError:
        return True


def agent_running():
    """A scheduled agent marks its run with _brain/.running-<name>; its chat leaves no session note."""
    return bool(glob.glob(os.path.join(ROOT, "_brain", ".running-*")))


def short_id(data):
    sid = str(data.get("session_id") or "")
    return sid.replace("-", "")[:8] or "nosession"


def existing_note(sid):
    hits = glob.glob(os.path.join(INBOX, f"*-{sid}.md")) + glob.glob(os.path.join(INBOX, "done", f"*-{sid}.md"))
    return hits[0] if hits else None


def user_messages(transcript_path):
    """Count what the person typed, not tool results."""
    n = 0
    try:
        with open(transcript_path, encoding="utf-8") as f:
            for line in f:
                try:
                    entry = json.loads(line)
                except ValueError:
                    continue
                if entry.get("type") != "user":
                    continue
                content = (entry.get("message") or {}).get("content")
                if isinstance(content, str) and content.strip():
                    n += 1
                elif isinstance(content, list) and any(b.get("type") == "text" for b in content if isinstance(b, dict)):
                    n += 1
    except (OSError, TypeError):
        pass
    return n


def files_changed():
    try:
        out = subprocess.run(["git", "-C", ROOT, "status", "--porcelain"],
                             capture_output=True, text=True, timeout=5).stdout
        ahead = subprocess.run(["git", "-C", ROOT, "rev-list", "--count", "@{u}..HEAD"],
                               capture_output=True, text=True, timeout=5).stdout.strip()
    except Exception:
        return False
    changed = [l for l in out.splitlines() if "_brain/inbox/" not in l]
    return bool(changed) or (ahead.isdigit() and int(ahead) > 0)


def pull():
    """On a computer, bring in what the cloud chats and the nightly job pushed, so a local chat starts from the latest files.
    Fast-forward only: it never merges and never touches local changes. Says something only when it could not."""
    if os.environ.get("CLAUDE_CODE_REMOTE") == "true":
        return ""                                         # a cloud chat starts from a fresh clone
    try:
        if not subprocess.run(["git", "-C", ROOT, "remote"], capture_output=True, text=True, timeout=5).stdout.strip():
            return ""
        r = subprocess.run(["git", "-C", ROOT, "pull", "--ff-only", "--quiet"], capture_output=True, text=True, timeout=20)
    except Exception:
        return "Could not reach GitHub to fetch the latest files. This chat works on the files as they are on this computer."
    if r.returncode != 0:
        return ("The files on this computer and on GitHub have both changed and could not be brought together automatically. "
                "Tell the person in one line, and run `git pull` to sort it out before changing files.")
    return ""


def rebuild():
    """Keep the task board and the Center current after a turn that changed files. Never fails the turn."""
    for script in ("tasks.py", "reader.py", "center.py"):
        try:
            subprocess.run([sys.executable, os.path.join(ROOT, "_brain", "system", script)] + (["all"] if script in ("tasks.py", "reader.py") else []),
                           capture_output=True, timeout=30)
        except Exception:
            pass


def start(data):
    if not_set_up():
        sid = short_id(data)
        rel = os.path.join("_brain", "inbox", f"{datetime.date.today().isoformat()}-{sid}.md")
        print("This second brain is not set up yet. If the person wants it, follow _brain/skills/setup.md. "
              f"If setup finishes in this chat, its session note is `{rel}`.")
        return 0
    if agent_running():
        return 0
    pulled = pull()
    if pulled:
        print(pulled)
    try:
        sys.path.insert(0, os.path.join(ROOT, "_brain", "system"))
        import center
        faults = [f"{a['title']} ({a['state']}: {a['note']})" for a in center.agent_status() if a["bad"]]
        if faults:
            print("Agents needing attention: " + "; ".join(faults) + " Tell the person in one line and offer /review.")
    except Exception:
        pass
    sid = short_id(data)
    path = existing_note(sid) or os.path.join(INBOX, f"{datetime.date.today().isoformat()}-{sid}.md")
    rel = os.path.relpath(path, ROOT)
    print(f"Session note for this chat: `{rel}`. Write it as soon as this chat does or settles "
          f"something worth keeping, keep it current, commit and push. Format: _brain/skills/session-note.md.")
    return 0


def stop(data):
    if data.get("stop_hook_active"):
        return 0
    if not_set_up() or agent_running():
        return 0
    changed = files_changed()
    if changed:
        rebuild()
    sid = short_id(data)
    if existing_note(sid):
        return 0
    if not changed and user_messages(data.get("transcript_path", "")) < MIN_USER_MESSAGES:
        return 0
    path = os.path.join("_brain", "inbox", f"{datetime.date.today().isoformat()}-{sid}.md")
    print(f"Before you finish: this chat has no session note yet. Write `{path}` following "
          f"_brain/skills/session-note.md, then commit and push. If nothing here is worth keeping, "
          f"write the note with the single line 'Nothing to file.'", file=sys.stderr)
    return 2


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    data = read_input()
    sys.exit(start(data) if mode == "start" else stop(data) if mode == "stop" else 0)
