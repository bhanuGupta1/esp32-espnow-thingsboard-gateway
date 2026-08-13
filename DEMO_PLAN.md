# Demo runsheet — 10 minutes + 5 minutes Q&A

Worth **15 marks** under *Presentation & Defense*. The top band requires "excellent demo
and confident, well-informed responses in Q&A" — so the demo has to work *and* you have to
be able to defend the design choices behind it.

---

## Before you walk in

**The night before**

- [ ] Both boards flashed with final firmware (sketch 04 on Board 1, sketch 05 on Board 2)
- [ ] `SEND_DUPLICATE_FOR_DEMO` is `0` in sketch 04 — you will flip it live, see Act 4
- [ ] ThingsBoard dashboard open in a browser tab, logged in
- [ ] Serial monitors ready for both COM ports
- [ ] Phone hotspot configured as a **fallback** in case eduroam misbehaves in the room

**In the room, 5 minutes before**

- [ ] Power both boards
- [ ] Run the channel check:
      `.\build.ps1 -Monitor -NoReset -Port COM4 -Seconds 15`
- [ ] `espnow_received_count` climbing → good. Frozen → the gateway landed on a different
      eduroam access point. Read the channel from the boot banner, put it in sketch 04,
      re-upload to Board 1. Two minutes.
- [ ] Confirm telemetry is arriving in ThingsBoard

**Screen layout.** Three windows visible at once: Board 1 serial, Board 2 serial, ThingsBoard
dashboard. The whole argument of this project is that data crosses from one to the other, and
the audience needs to see all three to follow it.

---

## The 10 minutes

### Act 1 — What it is (1 min)

Hold up the two boards. Physically separate them on the desk.

> "Two ESP32 boards. No wire between them. This one reads temperature and humidity and sends
> it by radio using ESP-NOW. This one reads its own sensor, receives the first board's data,
> merges both, and publishes to the cloud over MQTT."

Say the scope claim out loud, early:

> "This is a two-node prototype with a mesh-ready packet design. With two radios we can only
> demonstrate one hop — the packet carries TTL and hop count fields, but nothing is ever
> forwarded, because there is nowhere to forward it to."

Saying this yourself is worth more than being asked. It signals you understand the limit
rather than hoping nobody notices.

### Act 2 — The architecture (2 min)

Put the architecture diagram on screen. Cover the five knowledge domains explicitly — the
marking scheme allocates 25 marks to them, so name them as you go:

| Domain | What to say |
|---|---|
| **Networking** | ESP-NOW is connectionless, link-layer acknowledged, no IP stack. MQTT over TCP for the cloud leg. Two protocols, chosen for different jobs. |
| **Hardware** | ESP32-D0WD-V3, single 2.4 GHz radio — that constraint drives the whole design. DHT11 on one GPIO. |
| **Software** | Callback runs on the Wi-Fi task, work happens in `loop()`, FreeRTOS queue between them. |
| **Cloud** | ThingsBoard, MQTT 1883, access token as username, telemetry topic. |
| **Security** | Say what is and is not protected — see the security section of the portfolio. Do not skip this one. |

**The single-radio constraint is the best thing you have to explain.** An ESP32 has one
radio, so one channel. The gateway must join Wi-Fi for the cloud, and the access point
dictates its channel. So the channel is *discovered*, not chosen — which is why the gateway
must be flashed and running before the node can even be configured.

### Act 3 — Live data (2 min)

Point at Board 1's serial:

```
[NODE] Wi-Fi association: none (by design), status=6
[NODE] tx seq=42 temperature=21.4 C humidity=48.0 %
[NODE] send to 44:1D:64:F4:F1:C8 : OK (link-layer ack received)
```

> "Status 6 is disconnected — this board has no network connection at all. And that OK is a
> real acknowledgement from the other board's MAC layer, not just a queued send."

Point at Board 2's serial, then the dashboard. Same numbers in all three places.

**Then the moment that sells it: put your thumb on Board 1's sensor.**

Temperature climbs roughly 21 °C → 28 °C over about 15 seconds and the humidity drops.
Watch it move on the ThingsBoard chart. Take your thumb off and it relaxes back.

That single gesture proves the entire chain — sensor, ESP-NOW, gateway, MQTT, cloud — in
fifteen seconds, and it is far more convincing than any static screenshot.

### Act 4 — Deduplication (2 min)

Explain the key first: `(src_id, boot_id, seq)`.

> "`boot_id` is randomised every power-up. Without it, restarting the node would look
> identical to a replay attack — every packet would have a sequence number below the stored
> baseline and would be rejected forever. The node would never come back."

Two ways to show it:

**Safe option (recommended):** have a second board pre-flashed with `SEND_DUPLICATE_FOR_DEMO 1`
and swap it in. Or show the saved log `evidence/01_gateway_running_state.txt`:
`received=634 duplicates=82 invalid=0`.

**Live option:** re-upload with the flag on. Takes about 90 seconds and needs a working
laptop connection. Only do this if you have rehearsed it.

Then unplug Board 1 and keep talking. After 20 seconds:

```
node1_age_ms=21034   node1_online=false
```

> "The last known temperature is still published — the boolean carries the truth about
> freshness. That way the dashboard chart stays continuous instead of gapping, but nobody is
> misled into thinking stale data is current."

Plug it back in. New `boot_id`, sequence restarts at 1, accepted immediately, no duplicate flood.

### Act 5 — Cloud (2 min)

ThingsBoard dashboard. Both temperature traces on one chart.

> "Two physically separate sensors. One of them has no network connection of its own. They
> arrive as a single cloud stream because the gateway merges them at the edge — before the
> data ever leaves the local network."

Show the device page: State = **Active**, and Latest Telemetry with all ten keys.

### Act 6 — Limits and close (1 min)

Name your own limitations before anyone asks. Pick three:

- One hop only — cannot demonstrate multi-hop with two radios
- Unencrypted ESP-NOW, plain MQTT on 1883, token crosses the network in clear text
- Credentials compiled into firmware, recoverable over USB
