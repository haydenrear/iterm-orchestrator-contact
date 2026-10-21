# orc-contact

A skill-manager skill: one CLI that reaches the user by iMessage, Telegram, Gmail SMTP or
macOS notification. Built for the [iTerm orchestrator](https://github.com/haydenrear/iterm-orchestrator)
(`orc`), usable by any agent. See `SKILL.md` for usage and `references/channels.md` for why
these channels and not SMS gateways or Twilio.

```sh
skill-manager install github:haydenrear/orc-contact
orc-contact --setup && $EDITOR ~/.orc/contact.toml
orc-contact --test
```
