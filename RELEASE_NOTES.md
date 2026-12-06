# v1.14.1 - Lock/unlock request fix

## Fixed

Lock and unlock commands sent through Home Assistant/MQTT could fail with HTTP
415 `UNSUPPORTED_MEDIA_TYPE`, leaving the car unchanged even though Home
Assistant temporarily displayed `locking` or `unlocking`.

These commands now send an empty JSON object (`{}`) instead of an absent body,
matching their `Content-Type: application/json` header. This addresses the
request-format problem reported in [#339](https://github.com/Dielee/volvo2mqtt/issues/339).

The change is limited to lock and unlock. Climatization requests, sensor reads,
MQTT topics, and authentication behavior are unchanged.

Thanks to @askogrand for reporting #339, identifying the request-format problem,
and testing the lock workaround.

## Upgrade

Update the Home Assistant add-on or Docker image to `1.14.1` when available, then
restart or recreate it. No configuration changes are required for this fix.

## Validation

Regression tests inspect the HTTP requests prepared by `requests` without
contacting Volvo. They cover both lock and unlock and verify that climatization
requests retain their existing empty body.

The fix was also tested on a vehicle and reported working by the user.
The report in #339 confirms the workaround for lock only.
