---
name: iterm-orchestrator-contact
description: Use when an agent or the iterm-orchestrator orchestrator must reach the user off-terminal by text (iMessage or Telegram) or e-mail (Gmail SMTP), or when setting up those channels.
skill-imports: []
---

# iterm-orchestrator-contact

One command, `iterm-orchestrator-contact`, that delivers a short message to the user through the channels
configured in `~/.iterm-orchestrator/contact.toml`: `imessage` (Messages.app, free, no account), `telegram`
(a bot you own, free, works off-Mac), `mail` (Gmail SMTP with an app password), and
`notification` (macOS banner). Channels are tried in order; the first success wins.

```sh
iterm-orchestrator-contact "subject" "body"                 # route through configured channels
echo "long body" | iterm-orchestrator-contact "subject"     # body on stdin (what iterm-orchestrator's contact.command does)
iterm-orchestrator-contact --channel mail "subject" "body"  # force one channel
iterm-orchestrator-contact --test                           # send a test through every channel, report each
iterm-orchestrator-contact --setup                          # write ~/.iterm-orchestrator/contact.toml with comments
```

Exit 0 when at least one channel delivered; the failures are printed to stderr.

## Which text channel

Carrier e-mail-to-SMS gateways are gone (AT&T June 2025, T-Mobile Dec 2024; Verizon is
scheduled to end March 2027) and SMS APIs (Twilio, Telnyx, Plivo) need A2P 10DLC or
toll-free verification with an EIN, a privacy policy and weeks of review, so neither is a
personal alerting channel any more. `references/channels.md` has the research. The choices
that work today without registration:

| Channel | Needs | Reaches |
|---|---|---|
| `imessage` | Messages.app signed in on this Mac; with iPhone Text Message Forwarding it also reaches SMS numbers | your phone, free |
| `telegram` | a bot token from @BotFather and your chat id | any device, free, off-Mac |
| `mail` | Gmail address + 16-char app password (2-step verification on) | e-mail |
| `notification` | nothing | this Mac's screen |

## Secrets

Never put the Gmail app password or Telegram token in the TOML. `iterm-orchestrator-contact` reads them from
the macOS keychain (`iterm-orchestrator-contact/gmail`, `iterm-orchestrator-contact/telegram`) or the environment
(`ITERM_ORCHESTRATOR_GMAIL_APP_PASSWORD`, `ITERM_ORCHESTRATOR_TELEGRAM_TOKEN`). Store them with:

```sh
security add-generic-password -a gmail -s iterm-orchestrator-contact -w '<app password>' -U
security add-generic-password -a telegram -s iterm-orchestrator-contact -w '<bot token>' -U
```

## Wiring into iterm-orchestrator

In `~/.iterm-orchestrator/config.toml`:

```toml
[contact]
channels = ["command"]
command = ["iterm-orchestrator-contact"]
```

iterm-orchestrator appends the subject as the last argument and writes the body on stdin.
