# ThingsBoard configuration

Cloud-side work. No firmware changes, no hardware. Roughly 20 minutes.

This exists because **Cloud platform is one of the five assessed knowledge domains**, and a
device that only publishes telemetry uses almost none of what a cloud IoT platform actually
provides. Adding alarms and control demonstrates the rule engine and the downlink path, which
is the difference between using ThingsBoard as a database and using it as a platform.

---

## 1. Alarms — the rule engine

Alarms are ThingsBoard's headline feature and the clearest evidence of cloud-tier capability.
Three are worth creating; each takes about three minutes.

### Setup

**Entities → Device profiles → default → Alarm rules → Add alarm rule**

### Alarm A — remote node offline

| Field | Value |
|---|---|
| Alarm type | `Node offline` |
| Severity | **Major** |
| Condition | Key `node1_online` (boolean) **equals** `false` |
| Clear condition | Key `node1_online` **equals** `true` |

This is the one to demonstrate live: unplug Board 1, wait twenty seconds, and the alarm raises
itself in the ThingsBoard alarm table without anyone touching the dashboard. Plug it back in
and it clears.

### Alarm B — telemetry buffering

| Field | Value |
|---|---|
| Alarm type | `Cloud link degraded` |
| Severity | **Warning** |
| Condition | Key `buffered_now` (numeric) **greater than** `0` |
| Clear condition | `buffered_now` **equals** `0` |

Fires when the gateway starts queueing because the broker is unreachable. Worth having because
it detects a problem the telemetry itself cannot show — if data is not arriving, nothing
arrives to say so. The alarm raises on the *next successful* publish, when the queue drains.

### Alarm C — sensor fault

| Field | Value |
|---|---|
| Alarm type | `Gateway sensor fault` |
| Severity | **Minor** |
| Condition | Key `gateway_sensor_ok` **equals** `false` |
| Clear condition | `gateway_sensor_ok` **equals** `true` |

Distinguishes "the sensor is broken" from "the device is offline" — two failures that look
identical on a chart but need different responses.

### Why this matters for the report

Alarms move detection from the observer to the platform. Without them, a fault is only found
when somebody happens to look at a chart. This is the practical difference between monitoring
and observability, and it is worth one sentence in §7 of the portfolio.

---

## 2. RPC control widgets — the downlink

The gateway subscribes to `v1/devices/me/rpc/request/+` and implements three methods. Adding
control widgets proves the link is bidirectional.

**Open your dashboard → Edit → Add widget → Control widgets**

### Widget 1 — Update Server Attribute / RPC button: `getStatus`

| Field | Value |
|---|---|
| Widget | **RPC button** (Control widgets bundle) |
