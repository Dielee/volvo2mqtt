# v1.14.2 - Climate control request fix

## Fixed

Starting climatization through Home Assistant/MQTT could fail with HTTP 415
`UNSUPPORTED_MEDIA_TYPE`. Both `climatization-start` and `climatization-stop`
announced `Content-Type: application/json` but still sent no body in v1.14.1.

Both commands now send an empty JSON object (`{}`). Scheduled climatization
starts benefit from the same fix because they use the same command endpoint.
The lock/unlock fix from v1.14.1 is preserved. Sensor reads, OAuth requests,
MQTT topics, and timer behavior are unchanged.

This extends the request-format fix identified by @askogrand in
[#339](https://github.com/Dielee/volvo2mqtt/issues/339), which originally covered
lock/unlock.

## Upgrade

Update the Home Assistant add-on or Docker image to `1.14.2` when available, then
restart or recreate it. No configuration changes are required for this fix.

## Validation

Regression tests inspect prepared HTTP requests without contacting Volvo. They
cover the JSON bodies, headers, and timeouts for climatization start/stop and
lock/unlock.

Climatization start and stop were also tested on a vehicle and reported working
by the user.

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
