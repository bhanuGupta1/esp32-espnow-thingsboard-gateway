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
