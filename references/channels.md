# Text and e-mail channels for a personal alerting bot (researched 2026-10-21)

## E-mail: Gmail SMTP

`smtp.gmail.com:587` with STARTTLS and a 16-character **app password** (requires 2-step
verification on the Google account). Plain stdlib `smtplib`. No API project, no OAuth dance.
Store the app password in the macOS keychain, never in the TOML.

## Text: what no longer works

- **Carrier e-mail-to-SMS gateways** are effectively dead. AT&T shut `txt.att.net` on
  2025-06-17; T-Mobile's `tmomail.net` stopped delivering in December 2024 with silent
  failures; Verizon's `vtext.com` still delivers intermittently and is scheduled to end
  2027-03-31. Messages to dead gateways are dropped with no bounce, which is the worst
  failure mode for an alerting path.
  Sources: [PagerTree](https://pagertree.com/blog/email-to-sms-replacement),
  [SigSpan status page](https://sigspan.com/carrier-gateway-shutdown),
  [nvrtxt](https://www.nvrtxt.com/blog/email-to-text-shutdown).
- **SMS APIs (Twilio, Telnyx, Plivo, AWS SNS)** need A2P 10DLC brand/campaign registration
  for local numbers or toll-free verification, which since 2026 requires a business
  registration number (EIN), privacy policy and terms links, a Trust Hub profile, and up to
  six weeks of review; pending numbers are blocked from sending. Built for businesses, not
  for a script that texts its owner.
  Sources: [Twilio toll-free docs](https://www.twilio.com/docs/messaging/compliance/toll-free),
  [Twilio changelog on BRN](https://www.twilio.com/en-us/changelog/we-re-adding-business-registration-numbers-to-toll-free-verifica),
  [Telphi 2026 summary](https://www.telphiconsulting.com/blog/telphiconsulting.com/blog/twilio-toll-free-verification-2026),
  [Courier Twilio alternatives](https://www.courier.com/integrations/alternatives/twilio).

## Text: what works for one person

1. **iMessage via Messages.app (default).** AppleScript `send ... to participant`. Free, no
   registration, already signed in on the Mac that runs iterm-orchestrator. With *Text Message Forwarding*
   enabled on the iPhone the same path reaches plain SMS numbers. Only limitation: the Mac
   must be awake and signed in, which is true whenever iterm-orchestrator is useful.
2. **Telegram bot (fallback, off-Mac).** Create a bot with @BotFather, message it once, read
   your `chat_id` from `getUpdates`, then `sendMessage` over HTTPS. Free, instant, works from
   any machine. Chosen over Pushover (one-time fee, push only) and Textbelt (pay per text,
   US-only delivery guarantees are weak) because it needs no payment and has a stable API.
3. **Twilio** is left out on purpose; add it as a fourth sender if a verified number ever
   exists.
