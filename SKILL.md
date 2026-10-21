---
name: orc-contact
description: Use when an agent or the orc orchestrator must reach the user off-terminal by text (iMessage or Telegram) or e-mail (Gmail SMTP), or when setting up those channels.
skill-imports: []
---

# orc-contact

One command, `orc-contact`, that delivers a short message to the user through the channels
configured in `~/.orc/contact.toml`: `imessage` (Messages.app, free, no account), `telegram`
(a bot you own, free, works off-Mac), `mail` (Gmail SMTP with an app password), and
`notification` (macOS banner). Channels are tried in order; the first success wins.

```sh
orc-contact "subject" "body"                 # route through configured channels
echo "long body" | orc-contact "subject"     # body on stdin (what orc's contact.command does)
orc-contact --channel mail "subject" "body"  # force one channel
orc-contact --test                           # send a test through every channel, report each
orc-contact --setup                          # write ~/.orc/contact.toml with comments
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

Never put the Gmail app password or Telegram token in the TOML. `orc-contact` reads them from
the macOS keychain (`orc-contact/gmail`, `orc-contact/telegram`) or the environment
(`ORC_GMAIL_APP_PASSWORD`, `ORC_TELEGRAM_TOKEN`). Store them with:

```sh
security add-generic-password -a gmail -s orc-contact -w '<app password>' -U
security add-generic-password -a telegram -s orc-contact -w '<bot token>' -U
```

## Wiring into orc

In `~/.orc/config.toml`:

```toml
[contact]
channels = ["command"]
command = ["orc-contact"]
```

orc appends the subject as the last argument and writes the body on stdin.
