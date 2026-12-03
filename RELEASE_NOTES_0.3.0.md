# Release 0.3.0

Released: 2026-12-03

## ✨ Private topics

A topic can be limited to selected users with the new optional `allowed_users` field of `set_topic`.
For everyone else the topic does not exist: it is not on their card, they cannot subscribe to it,
test it or send to it, and `send` skips them even if they subscribed earlier.

- Omit `allowed_users` to keep the current list; `[]` opens the topic to everyone again.
- Automations and admins can still send to a private topic.
- Admins get no exception on the card or for subscribing and testing.
- The card skips unknown ids in its `topics:` option for non-admins; admins still see the hint.
- Existing topics and subscriptions are unchanged, no migration.

## ⚠️ Downgrading

Version 0.2.0 ignores `allowed_users`: after a downgrade private topics are visible to everyone again.

## 🔄 Update Instructions

1. Update via HACS
2. Restart Home Assistant
3. Reload the browser page so the new card is picked up
