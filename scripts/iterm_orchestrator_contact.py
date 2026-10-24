#!/usr/bin/env python3
"""iterm-orchestrator-contact: deliver a short message to the user by iMessage, Telegram, Gmail SMTP or a
macOS notification. Stdlib only. Config: ~/.iterm-orchestrator/contact.toml. Secrets: keychain or env."""
from __future__ import annotations

import argparse
import json
import os
import smtplib
import subprocess
import sys
import urllib.parse
import urllib.request
from email.message import EmailMessage
from pathlib import Path

try:  # Python 3.11+
    import tomllib
except ModuleNotFoundError:  # macOS /usr/bin/python3 is 3.9: read the flat subset contact.toml uses
    tomllib = None

HOME = Path(os.environ.get("ITERM_ORCHESTRATOR_HOME", Path.home() / ".iterm-orchestrator"))
CONFIG = HOME / "contact.toml"

DEFAULT_CONFIG = """# ~/.iterm-orchestrator/contact.toml — channels tried in order; first success wins.
channels = ["notification"]   # imessage | telegram | mail | notification

[imessage]
to = ""            # phone (+15551234567) or Apple ID e-mail; Messages.app must be signed in

[telegram]
chat_id = ""       # your chat id (message the bot, then GET https://api.telegram.org/bot<token>/getUpdates)
# token: keychain `security add-generic-password -a telegram -s iterm-orchestrator-contact -w <token> -U` or ITERM_ORCHESTRATOR_TELEGRAM_TOKEN

[mail]
from = ""          # your Gmail address
to = ""            # recipient (defaults to from)
host = "smtp.gmail.com"
port = 587
# app password: keychain `security add-generic-password -a gmail -s iterm-orchestrator-contact -w <app password> -U` or ITERM_ORCHESTRATOR_GMAIL_APP_PASSWORD
"""


def parse_toml_subset(text: str) -> dict:
    """[section] headers and `key = value` lines with string, integer, boolean or string-array
    values: everything contact.toml needs, for Pythons without tomllib."""
    import ast
    root: dict = {}
    cur = root
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("[") and line.endswith("]"):
            cur = root.setdefault(line[1:-1].strip(), {})
            continue
        key, _, val = line.partition("=")
        val = val.strip()
        if val[:1] in "\"[":  # drop a trailing comment outside the literal
            close = val.rfind(val[0] if val[0] == '"' else "]")
            val = val[: close + 1]
        else:
            val = val.split("#", 1)[0].strip()
        if val in ("true", "false"):
            cur[key.strip()] = val == "true"
        else:
            cur[key.strip()] = ast.literal_eval(val)
    return root


def load_config() -> dict:
    text = CONFIG.read_text() if CONFIG.exists() else DEFAULT_CONFIG
    return tomllib.loads(text) if tomllib else parse_toml_subset(text)


def secret(account: str, env: str) -> str | None:
    if os.environ.get(env):
        return os.environ[env]
    try:
        out = subprocess.run(
            ["security", "find-generic-password", "-a", account, "-s", "iterm-orchestrator-contact", "-w"],
            capture_output=True, text=True, timeout=10, check=False,
        )
        if out.returncode == 0 and out.stdout.strip():
            return out.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        pass
    return None


def osascript(script: str) -> None:
    out = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=30, check=False)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip() or f"osascript exited {out.returncode}")


def as_str(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", '" & linefeed & "') + '"'


def send_notification(cfg: dict, subject: str, body: str) -> None:
    osascript(f"display notification {as_str(body[:240])} with title {as_str(subject)} subtitle \"iterm-orchestrator\"")


def send_imessage(cfg: dict, subject: str, body: str) -> None:
    to = (cfg.get("imessage") or {}).get("to", "")
    if not to:
        raise RuntimeError("imessage.to is empty")
    text = f"{subject}\n{body}" if body else subject
    osascript(
        "tell application \"Messages\"\n"
        "set svc to 1st account whose service type = iMessage\n"
        f"set who to participant {as_str(to)} of svc\n"
        f"send {as_str(text)} to who\n"
        "end tell"
    )


def send_telegram(cfg: dict, subject: str, body: str) -> None:
    chat_id = str((cfg.get("telegram") or {}).get("chat_id", ""))
    token = secret("telegram", "ITERM_ORCHESTRATOR_TELEGRAM_TOKEN")
    if not chat_id or not token:
        raise RuntimeError("telegram.chat_id or token missing")
    text = f"*{subject}*\n{body}" if body else subject
    data = urllib.parse.urlencode({"chat_id": chat_id, "text": text[:4000], "parse_mode": "Markdown"}).encode()
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/sendMessage", data=data)
    with urllib.request.urlopen(req, timeout=15) as resp:
        payload = json.loads(resp.read().decode())
    if not payload.get("ok"):
        raise RuntimeError(f"telegram: {payload}")


def send_mail(cfg: dict, subject: str, body: str) -> None:
    m = cfg.get("mail") or {}
    sender = m.get("from", "")
    to = m.get("to") or sender
    password = secret("gmail", "ITERM_ORCHESTRATOR_GMAIL_APP_PASSWORD")
    if not sender or not password:
        raise RuntimeError("mail.from or Gmail app password missing")
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = sender, to, f"[iterm-orchestrator] {subject}"
    msg.set_content(body or subject)
    with smtplib.SMTP(m.get("host", "smtp.gmail.com"), int(m.get("port", 587)), timeout=20) as s:
        s.ehlo()
        s.starttls()
        s.login(sender, password)
        s.send_message(msg)


SENDERS = {"notification": send_notification, "imessage": send_imessage, "telegram": send_telegram, "mail": send_mail}


def deliver(cfg: dict, channels: list[str], subject: str, body: str, all_channels: bool = False) -> list[tuple[str, str | None]]:
    results: list[tuple[str, str | None]] = []
    for ch in channels:
        fn = SENDERS.get(ch)
        if fn is None:
            results.append((ch, "unknown channel"))
            continue
        try:
            fn(cfg, subject, body)
            results.append((ch, None))
            if not all_channels:
                break
        except Exception as e:  # noqa: BLE001 — report and try the next channel
            results.append((ch, str(e)))
    return results


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="iterm-orchestrator-contact", description=__doc__)
    ap.add_argument("subject", nargs="?")
    ap.add_argument("body", nargs="?")
    ap.add_argument("--channel", action="append", help="force these channels (repeatable)")
    ap.add_argument("--test", action="store_true", help="send a test through every configured channel")
    ap.add_argument("--setup", action="store_true", help="write a commented ~/.iterm-orchestrator/contact.toml")
    a = ap.parse_args(argv)

    if a.setup:
        CONFIG.parent.mkdir(parents=True, exist_ok=True)
        if CONFIG.exists():
            print(f"{CONFIG} exists; not overwriting", file=sys.stderr)
            return 1
        CONFIG.write_text(DEFAULT_CONFIG)
        print(f"wrote {CONFIG}")
        return 0

    cfg = load_config()
    channels = a.channel or list(cfg.get("channels") or ["notification"])
    if a.test:
        results = deliver(cfg, channels, "iterm-orchestrator-contact test", "If you can read this, the channel works.", all_channels=True)
        for ch, err in results:
            print(f"{ch}: {'ok' if err is None else 'FAILED ' + err}")
        return 0 if any(err is None for _, err in results) else 1

    if not a.subject:
        ap.error("subject required")
    body = a.body if a.body is not None else (sys.stdin.read() if not sys.stdin.isatty() else "")
    # iterm-orchestrator's contact.command appends the subject LAST; accept "body subject" ordering when stdin had the body.
    results = deliver(cfg, channels, a.subject, body.strip())
    ok = any(err is None for _, err in results)
    for ch, err in results:
        if err is not None:
            print(f"{ch}: {err}", file=sys.stderr)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
