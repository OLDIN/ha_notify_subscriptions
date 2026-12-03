# Notify Subscriptions for Home Assistant

Every Home Assistant user decides **which** notifications they get and **on which of their devices**.
Automations stop listing phones: they send to a *topic*, and the integration delivers it to everyone
subscribed to that topic.

```yaml
action: notify_subscriptions.send
data:
  topic: power_change
  title: "⚠️ Power"
  message: "The power is off"
```

## Concepts

| | What it is | Who manages it |
|---|---|---|
| **Channel** | Where a notification can be delivered for a user. Companion app phones and computers are found automatically; any other notify service or entity (Telegram, e-mail, …) can be added and bound to a user. | automatic / admin |
| **Topic** | What a notification is about: `air_raid`, `power_change`, `washer_done`, … Each topic has a default for users who never changed it (`all` or `off`). | admin |
| **Subscription** | A user's choice per topic: `off`, `all` (every device of mine, including new ones) or `picked` (only selected devices). | each user |

The owner of a Companion app device is taken from its registration, so nothing has to match by name.

## Installation

1. HACS → three dots → **Custom repositories** → add `https://github.com/OLDIN/ha_notify_subscriptions` (Integration).
2. Install **Notify Subscriptions** and restart Home Assistant.
3. **Settings → Devices & services → Add integration → Notify Subscriptions**.

## Setup

Create topics (admin only), for example in **Developer tools → Actions**:

```yaml
action: notify_subscriptions.set_topic
data:
  id: air_raid
  name: Air raid alert
  icon: mdi:bell-ring
  default_mode: all          # users who never changed it get it on all their devices
  data:                      # optional, sent with every notification of the topic
    push:
      interruption-level: time-sensitive
```

Add a channel that is not a Companion app (admin only):

```yaml
action: notify_subscriptions.set_channel
data:
  id: telegram_andrii
  user_id: 0123456789abcdef0123456789abcdef   # Settings → People → Users (Advanced mode before 2026.4)
  name: Telegram
  target: notify.telegram_andrii               # notify service or notify entity
```

## Actions

| Action | Who | What it does |
|---|---|---|
| `notify_subscriptions.send` | automations | Sends `title`/`message`/`data` to every subscriber of `topic`. Returns which channels got it and which failed; one failing channel never blocks the others. |
| `notify_subscriptions.set_subscription` | the calling user | `mode`: `off`, `all`, `picked`, or `toggle` with `channel` to flip one device. Changes only the caller's subscription. |
| `notify_subscriptions.test` | the calling user | Sends a test of the topic to the caller's own subscribed channels. |
| `notify_subscriptions.set_topic` / `remove_topic` | admin | Manage topics. Removing a topic removes its subscriptions. |
| `notify_subscriptions.set_channel` / `remove_channel` | admin | Manage non-Companion channels. |
| `notify_subscriptions.import_legacy` | admin | Imports an `input_text` list of `u:<user_id>` / `d:<device_tracker>` tokens as subscriptions to a topic. Users that are not listed are set to `off`. |

### Private topics

A topic can be limited to some users with `allowed_users` (user ids, shown in **Settings → People → Users**
when you open a user; before Home Assistant 2026.4 the Users tab needs **Advanced mode** in your
profile). For everyone else the topic does not exist: it is not on their card, they cannot
subscribe to it, test it or send to it, and `send` skips them even if they subscribed earlier.
Automations and admins can still send to it.

```yaml
action: notify_subscriptions.set_topic
data:
  id: parcels
  name: Parcels
  allowed_users: ["USER_ID"]
```

Leave `allowed_users` out to keep the current list; pass `[]` to open the topic to everyone again.
`set_topic` replaces `name`, `icon`, `default_mode` and `data`, so pass their current values too.
Admins get no exception on the card or for subscribing and testing.

## Dashboard card

The integration ships `custom:notify-subscriptions-card` and adds it to the dashboard resources by
itself (storage-mode dashboards). Every user sees only their own devices and subscriptions:

![Card](tests/js/__snapshots__/settings-page.png)

```yaml
type: custom:notify-subscriptions-card
title: Power            # optional heading
icon: mdi:flash         # optional heading icon
topics:                 # optional: which topics and in which order (default: all)
  - power_change
  - power_warning
```

For each topic the user picks **Off / All mine / Picked**, taps devices to turn them on or off, and can
send a test to themselves. New devices and topics show up without editing the dashboard.

YAML-mode dashboards: add the resource by hand —
`/notify_subscriptions_static/notify-subscriptions-card.js` (JavaScript module).

## Development

```bash
scripts/setup_dev_env.sh            # once: .venv-ha with Home Assistant + test dependencies (Python 3.13)
npm ci                              # once: card test dependencies (vitest, puppeteer + Chromium)
.venv-ha/bin/pytest                 # tests against a real Home Assistant core
npm test                            # card tests + image snapshots (tests/js/__snapshots__)
scripts/dev_ha_ui.sh up             # real HA on http://127.0.0.1:8125 (admin / notify1234) with demo topics
scripts/dev_ha_ui.sh send air_raid "Test"   # shows up as a persistent notification in the HA UI
scripts/dev_ha_ui.sh down
```

`scripts/check.sh` runs locally what CI runs: pre-commit (ruff, whitespace, yaml), mypy, pytest, the
card tests and hassfest. Only the HACS validation needs GitHub: it checks the repository description and topics.
`pre-commit install` (once) adds two git hooks: fast checks (ruff, whitespace) before each commit, and
`scripts/check.sh push` (mypy, pytest, card tests, hassfest) before each push.

After an intentional change of the card's look: `rm tests/js/__snapshots__/*.png && npm test`, check the new
pictures and commit them (or run the CI workflow with *update-snapshots* and take them from the artifact).

Releases: see [docs/VERSION_MANAGEMENT.md](docs/VERSION_MANAGEMENT.md) (`python scripts/bump_version.py patch --pr`,
the Release workflow tags and publishes after the merge).

## License

MIT
