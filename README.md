# P1 — ESP-NOW Sensor Mesh + Cloud Bridge

Two ESP32 DevKit boards. Board 1 measures temperature and humidity and sends the reading
wirelessly. Board 2 measures its own temperature and humidity, receives Board 1's reading,
combines the two, and publishes a single JSON payload to ThingsBoard over MQTT.

There is no wire between the two boards. ESP-NOW is the entire link.

---

## 1. What this is, described honestly

This is a **two-node ESP-NOW prototype with a mesh-ready packet design.** It is not a
demonstrated multi-hop mesh, and the report should not claim to be one.

With two radios the physical topology can only be one hop: a root and a node. The packet
carries `ttl` and `hop_count` fields, and the addressing is source/destination based rather
than broadcast, so the format would not have to change if a third board were added and
forwarding logic written. But no packet in this project is ever forwarded, because there is
nowhere to forward it to. Claiming a working mesh from a one-hop link is the single easiest
way to lose marks on an otherwise solid project.

What **is** genuinely demonstrated:

| Concept | How it shows up |
|---|---|
| Peer-to-peer wireless without an access point | Board 1 never associates with the router, yet its data reaches the cloud |
| Root / gateway addressing | `src_id` / `dst_id` in every packet; Board 1 unicasts to Board 2's MAC |
| Edge aggregation | Board 2 merges two sensor sources into one payload before it leaves the network |
| Cloud fan-in | Two physical sensors, one MQTT device, one telemetry stream |
| Duplicate packet detection | `(src_id, boot_id, seq)` dedup with a `duplicate_count` counter |
| Local vs remote readings | `gateway_*` and `node1_*` keys published side by side |
| Liveness detection | `node1_online` flips to false 20 s after the last valid packet |

---

## 2. Hardware

- 2 × generic ESP32 DevKit, USB-C
- 2 × blue three-pin DHT11 temperature/humidity modules
- 2 × breadboards
- Jumper wires, USB data cables

No Raspberry Pi. No external LEDs or resistors. No wire between the boards.

### Board 1 — Remote Sensor Node

| Wire | ESP32 pin | DHT11 pin |
|---|---|---|
| Green | `3V3` | `+` / `VCC` |
| Orange | `GND` | `-` / `GND` |
| Yellow | `D4` = **GPIO4** | `S` / `OUT` / `DATA` |

### Board 2 — Root Gateway + Local Sensor

| Wire | ESP32 pin | DHT11 pin |
|---|---|---|
| Green | `3V3` | `+` / `VCC` |
| Orange | `GND` | `-` / `GND` |
| Yellow | `D5` = **GPIO5** | `S` / `OUT` / `DATA` |

The silkscreen label `D4` means GPIO4. The Arduino API takes the integer `4`, never the
string `"D4"`. Same for `D5` and `5`.

### Safety rules

- Both boards straddle the breadboard centre gap.
- Nothing connects to `VIN` or `EN`.
- Never join the two ESP32 boards with jumper wires. ESP-NOW is the link.
- Each board is powered separately over USB.
- **Connect only one board while uploading.** Two attached boards make it trivially easy to
  flash the gateway firmware onto the sensor node.
- Both boards are powered at the same time for the final demonstration.
- Sensors run at **3.3 V**. The three-pin DHT11 modules include their own data-line pull-up,
  so no external resistor is needed.

---

## 3. Why there are two sensors

Board 1 measures its own local environment and transmits it. Board 2 measures its own local
environment, receives Board 1's, and publishes both.

Without Board 2's sensor the project would only prove "a radio link works". With it, Board 2
is doing what a real gateway does: contributing its own data, merging it with data from the
field, and presenting one coherent view upstream. That merge step is the aggregation the
project is actually about.

---

## 4. Software substitution: DHT11 instead of BMP280

The original brief specified BMP280 pressure/temperature sensors. **The available hardware is
DHT11.** This is a deliberate, documented substitution.

Consequences, stated plainly:

- Measured quantities are **temperature (°C) and relative humidity (%)**.
- **No pressure is measured anywhere in this project.** No altitude either.
- No BMP280 libraries are installed and no I²C bus is used. The DHT11 is a single-wire
  bit-banged protocol on one GPIO, not an I²C device.
- The DHT11 is a low-resolution part: roughly ±2 °C and ±5 % RH, integer-ish steps. It is
  adequate for demonstrating a data pipeline and inadequate for precision claims.
- A DHT11 must not be read faster than once per second. This project reads every 2 s.

Everything else in the design — ESP-NOW, addressing, dedup, aggregation, MQTT, the dashboard
— is unaffected by the sensor choice.

---

## 5. Architecture

```
   BOARD 1  (Remote Sensor Node, node_id = 1)
   ┌──────────────────────────────┐
   │ DHT11 on GPIO4               │
   │ Wi-Fi station mode, radio up │
   │ NOT associated with any AP   │
   │ channel pinned by hand       │
   └──────────────┬───────────────┘
                  │  ESP-NOW unicast, 26-byte packet, every 5 s
                  │  addressed to Board 2's station MAC
                  ▼
   BOARD 2  (Root Gateway + Local Sensor, root_id = 0)
   ┌──────────────────────────────┐
   │ DHT11 on GPIO5               │
   │ associated with 2.4 GHz AP   │  <-- the AP decides the channel
   │ ESP-NOW receiver on that ch. │
   │ validate -> dedup -> merge   │
   └──────────────┬───────────────┘
                  │  MQTT, port 1883, every 10 s
                  │  topic v1/devices/me/telemetry
                  ▼
             ThingsBoard
```

### The single most important constraint

An ESP32 has **one radio**, so it is on **one channel** at a time. ESP-NOW frames are only
heard by a receiver sitting on the same channel.

Board 2 must join the access point to reach the cloud, and **the access point dictates Board
2's channel.** Board 2 cannot choose. So the channel is a value Board 2 *discovers and
reports*, and Board 1 is pinned to it by hand.

That is the whole reason for the upload order below: Board 2 goes first because it is the one
that finds out what the channel is.

### Packet format — 26 bytes

| Field | Type | Purpose |
|---|---|---|
| `version` | `uint8` | protocol version, `1`. Rejected if it does not match. |
| `msg_type` | `uint8` | `1` = sensor data. Room for future message types. |
| `src_id` | `uint8` | `1` = Board 1 |
| `dst_id` | `uint8` | `0` = root/gateway |
| `boot_id` | `uint32` | random per power-up. Distinguishes a restart from a replay. |
| `seq` | `uint32` | monotonic within one boot |
| `ttl` | `uint8` | `3`. Carried, never decremented — nothing to forward to. |
| `hop_count` | `uint8` | `0`. Same: mesh-ready, not mesh-exercised. |
| `temperature_c` | `float` | °C |
| `humidity_pct` | `float` | % RH |
| `uptime_ms` | `uint32` | sender's `millis()`, so the receiver can see node liveness |

26 bytes against an ESP-NOW limit of 250. `#pragma pack(1)` removes padding, and a
`static_assert(sizeof(mesh_packet_t) == 26)` in **both** sketches guarantees the two copies
of the struct agree. There is no shared-header mechanism between Arduino sketch folders, so
the struct is duplicated; the assertion is what stops that duplication from silently rotting
into "the gateway rejects every packet on length".

No checksum field. 802.11 already CRC-checks every frame it delivers, and the gateway's
length + version + range checks catch anything structurally wrong.

### Gateway validation

Every arriving frame must pass all of the following or it is discarded and counted as
invalid:

- length **exactly** `sizeof(mesh_packet_t)` — not "at least"
- `version == 1`
- `msg_type == 1`
- `dst_id == 0`
- `src_id == 1`
- neither float is `NaN`
- `-40 ≤ temperature_c ≤ 80`
- `0 ≤ humidity_pct ≤ 100`

The bounds are deliberately wider than the DHT11's own rated range so a cold room is not
mistaken for corruption. They are tuning knobs at the top of sketch 05.

### Duplicate detection

Key: `(src_id, boot_id, seq)`. Strategy: **strict last-sequence-wins** — within one sender
session, any sequence number at or below the highest already accepted is a duplicate.

That works because ESP-NOW unicast is acknowledged at the link layer and does not reorder over
a two-radio link, so a low sequence number means a retransmission rather than a late arrival. A
sliding-window scheme would tolerate reordering, but nothing here reorders. A sequence number
that jumps *forward* is treated as a gap, not a duplicate: those packets were lost, not
repeated, so the reading is accepted and the baseline moves up.

`boot_id` is the load-bearing part. When Board 1 restarts, its sequence numbers go back to 1.
Without `boot_id`, that looks identical to a glitch replaying old packets, and every
post-restart packet would be rejected forever — the node would simply never come back. With
it, a changed `boot_id` tells the gateway "new session, rebase".

### Callback discipline

The ESP-NOW receive callback runs on the **Wi-Fi task**, not the Arduino task. It validates,
copies into a FreeRTOS queue, and returns. It does no MQTT, no sensor reads, no delays, and
no Serial printing. Blocking that callback starves the Wi-Fi driver, drops the frames queued
behind the one being handled, and can trip the task watchdog.

Dedup, bookkeeping, logging, and publishing all happen in `loop()`, where blocking is
harmless. A queue is used rather than a shared struct plus a flag because it gives correct
cross-task handoff without hand-rolled locking.

All scheduling in sketches 04 and 05 uses `millis()` comparisons. No blocking `delay()` in
either main loop.

---

## 6. Environment

Arduino IDE projects. Not PlatformIO.

| Setting | Value |
|---|---|
| Board | **ESP32 Dev Module** |
| FQBN (arduino-cli) | `esp32:esp32:esp32` |
| Core | Arduino-ESP32 **3.3.3** (stable 3.x, built on ESP-IDF 5.5) |
| Serial Monitor | **115200** |

### Libraries

| Library | Author | Version used |
|---|---|---|
| DHT sensor library | Adafruit | 1.4.7 |
| Adafruit Unified Sensor | Adafruit | 1.1.15 |
| PubSubClient | Nick O'Leary | 2.8 |

Built-in headers used: `WiFi.h`, `esp_now.h`, `esp_wifi.h`.

Install via **Tools → Manage Libraries…** in the IDE, or on the command line:

```
arduino-cli lib install "DHT sensor library" "Adafruit Unified Sensor" "PubSubClient"
```
