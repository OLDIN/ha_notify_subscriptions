## Fixed

- **The card no longer turns into "Configuration error" when a dashboard is opened while Home Assistant is starting.** The card file was served by the integration itself, so until the integration was loaded the browser got a 404, and the error stayed until the page was reloaded. The integration now copies the card to `config/www/notify_subscriptions/`, which Home Assistant serves from the first second.
- If the card is opened before the integration is loaded, it waits and fills in by itself.

After this update restart Home Assistant. The first restart still uses the old address; from the next one on, the card is there during the start.
