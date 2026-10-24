# iterm-orchestrator-contact

A skill-manager skill: one CLI that reaches the user by iMessage, Telegram, Gmail SMTP or
macOS notification. Built for the [iTerm orchestrator](https://github.com/haydenrear/iterm-orchestrator)
(`iterm-orchestrator`), usable by any agent. See `SKILL.md` for usage and `references/channels.md` for why
these channels and not SMS gateways or Twilio.

```sh
skill-manager install github:haydenrear/iterm-orchestrator-contact
iterm-orchestrator-contact --setup && $EDITOR ~/.iterm-orchestrator/contact.toml
iterm-orchestrator-contact --test
```
