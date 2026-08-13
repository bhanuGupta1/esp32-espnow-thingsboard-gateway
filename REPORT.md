# P1 — ESP-NOW Sensor Mesh with Cloud Bridge

**Course:** [course code]
**Authors:** [Member A], [Member B]
**Date:** 3 August 2026

---

## 1. Introduction

This project implements a two-node wireless sensor system built from two ESP32 development
boards. One board measures temperature and humidity and transmits its readings over ESP-NOW,
a connectionless peer-to-peer protocol. The second board measures its own local environment,
receives the first board's readings wirelessly, merges both datasets, and publishes the
combined result to a ThingsBoard cloud instance over MQTT.

No wire connects the two boards. Each is powered independently over USB, and the only link
between them is a 2.4 GHz radio.

**Scope, stated up front.** This is a **two-node ESP-NOW prototype with a mesh-ready packet
design**. It is not a demonstrated multi-hop mesh network. With two radios the physical
topology can only ever be one hop: a root and a node. The packet format carries `ttl` and
`hop_count` fields and uses source/destination addressing rather than broadcast, so it would
not have to change if a third board were added and forwarding logic written — but no packet
in this project is ever forwarded, because there is nowhere to forward it to. This
distinction is maintained throughout the report.

What the system does demonstrate:

| Concept | How it appears |
|---|---|
| Peer-to-peer wireless without an access point | Board 1 never associates with the router, yet its data reaches the cloud |
| Root/gateway addressing | `src_id`/`dst_id` in every packet; unicast to a specific MAC |
| Edge aggregation | Board 2 merges two sensor sources before data leaves the network |
| Cloud fan-in | Two physical sensors, one cloud device, one telemetry stream |
| Duplicate detection | `(src_id, boot_id, seq)` key with a rejection counter |
| Liveness detection | `node1_online` flips false 20 s after the last valid packet |

---

## 2. Hardware

### 2.1 Components

| Item | Quantity | Notes |
|---|---|---|
| ESP32 DevKit (USB-C) | 2 | ESP32-D0WD-V3 rev 3.1, dual core, 240 MHz |
| DHT11 temperature/humidity module | 2 | Three-pin, integrated pull-up resistor |
| Breadboard | 2 | Half-size |
| Jumper wires | — | Female-to-female / female-to-male |
| USB data cables | 2 | Separate power for each board |

No Raspberry Pi, no external LEDs or resistors, and no wired connection between the boards.

### 2.2 Wiring

**Board 1 — Remote Sensor Node**

| Wire colour | ESP32 pin | DHT11 pin |
|---|---|---|
| Green | `3V3` | `+` / VCC |
| Orange | `GND` | `−` / GND |
| Yellow | `D4` = **GPIO4** | `S` / OUT / DATA |

**Board 2 — Root Gateway + Local Sensor**

| Wire colour | ESP32 pin | DHT11 pin |
|---|---|---|
| Green | `3V3` | `+` / VCC |
| Orange | `GND` | `−` / GND |
| Yellow | `D5` = **GPIO5** | `S` / OUT / DATA |

The silkscreen labels `D4` and `D5` correspond to GPIO4 and GPIO5. The Arduino API takes
the integer pin number, so the code uses `4` and `5` rather than the string labels.

### 2.3 Safety constraints observed

- Both ESP32 boards straddle the breadboard centre gap, so opposing pin rows are not
  shorted together.
- Nothing is connected to `VIN` or `EN`.
- Both sensors run at 3.3 V. The three-pin DHT11 modules carry their own data-line pull-up,
  so no external resistor was required.
- Only one board was connected during each firmware upload, to eliminate the risk of
  flashing the wrong image to the wrong board.
- Both boards are powered simultaneously for operation.

### 2.4 Photographic evidence

- `photo_01_both_boards_no_wire.jpeg` — both boards operating, separately powered, with no
  physical connection between them. This is the primary evidence that the link is wireless.
- `photo_02_wiring_detail_dht11.jpeg` — wire colours and DHT11 module.
- `photo_03_board_on_breadboard.jpeg` — ESP32 straddling the breadboard centre gap, pin
  labels legible.

---

## 3. Hardware substitution: DHT11 in place of BMP280

The original project brief specified BMP280 pressure and temperature sensors. The hardware
actually available was DHT11. This is a documented substitution, and it changes what the
system measures.

**Consequences:**

- The measured quantities are **temperature (°C) and relative humidity (% RH)**. No
  pressure is measured anywhere in this project, and no altitude is derived.
- The DHT11 uses a single-wire bit-banged protocol on one GPIO, not I²C. No I²C bus is used
  and no BMP280 libraries are installed.
- The DHT11 is a low-resolution part: approximately ±2 °C and ±5 % RH, with roughly 1 °C
  quantisation. This is visible in the results as stepped rather than smooth traces.
- The sensor must not be read more often than once per second. The implementation reads
  every two seconds.

**What is unaffected.** The substitution changes only the sensing layer. ESP-NOW transport,
packet design, addressing, deduplication, aggregation, MQTT publishing and the cloud
dashboard are all independent of which sensor supplies the numbers. Substituting humidity
for pressure gave the system two measurands rather than one, which is arguably a slightly
richer demonstration of the aggregation logic than temperature-plus-pressure would have been,
since both quantities come from the same sensor and travel through the same code path.

### 3.1 Assessment: did the substitution weaken the demonstration?

On balance, no — but it moved the cost from one place to another rather than eliminating it.

**What was genuinely lost.** Two things. First, no I²C experience. A BMP280 is an I²C device,
so the original brief would have required handling device addressing, bus pull-ups, and
potentially two devices sharing one bus. The DHT11 is a single-wire bit-banged protocol on
one GPIO with the pull-up already on the module, which is strictly simpler. That is a
reduction in scope, and it is fair to say the sensing layer of this project is easier than
the brief intended.

Second, resolution. The DHT11 quantises to roughly 1 °C, which is why the dashboard traces in
§8 appear as staircases rather than curves. A BMP280 resolves to about 0.01 °C and would have
produced visibly smoother, more convincing charts from identical code.

**What was unaffected.** Everything above the sensing layer. The packet carries two `float`
values and does not care what physical quantity they represent; ESP-NOW transport,
addressing, deduplication, aggregation, MQTT publishing and the dashboard are all identical
regardless of sensor. Since the project's stated aims are about the *network and data path*
rather than about sensing, the substitution leaves the assessed content intact.

**What was arguably gained.** Humidity turned out to be a better demonstration variable than
pressure would have been. Indoor barometric pressure is very nearly static over the timescale
of a live demonstration — it would have produced a flat line for several hours. Humidity
responds within seconds to a hand or breath near the sensor. During testing, warming Board 1's
sensor by hand drove its reading from 21.4 °C to 28.9 °C with humidity falling from 48 % to
31 %, and both relaxed back toward ambient once released (§8.7). That visible, controllable,
bidirectional response makes it possible to prove the entire chain — sensor to ESP-NOW to
gateway to MQTT to dashboard — live in about fifteen seconds. A pressure sensor could not
have done that indoors.

The honest summary is that the substitution simplified the hardware interface, degraded the
chart resolution, and improved the demonstrability. For a project assessed on the data path
rather than on sensing, that is close to a neutral trade.

---

## 4. Architecture

### 4.1 Topology

```
   BOARD 1  (Remote Sensor Node, node_id = 1)
   MAC 44:1D:64:F5:FA:24
   ┌──────────────────────────────┐
   │ DHT11 on GPIO4               │
   │ Wi-Fi station mode, radio up │
   │ NOT associated with any AP   │
   │ channel pinned manually      │
   └──────────────┬───────────────┘
                  │  ESP-NOW unicast, 26-byte packet, every 5 s
                  │  addressed to Board 2's station MAC
                  ▼
   BOARD 2  (Root Gateway + Local Sensor, root_id = 0)
   MAC 44:1D:64:F4:F1:C8
   ┌──────────────────────────────┐
   │ DHT11 on GPIO5               │
   │ associated with 2.4 GHz AP   │  ← the AP determines the channel
   │ ESP-NOW receiver, same ch.   │
   │ validate → dedup → merge     │
   └──────────────┬───────────────┘
                  │  MQTT, port 1883, every 10 s
                  │  topic v1/devices/me/telemetry
                  ▼
             ThingsBoard Cloud
```

### 4.2 The single-radio constraint

This is the governing design constraint of the entire project.

An ESP32 has one radio and is therefore on one channel at any instant. ESP-NOW frames are
only heard by a receiver sitting on that same channel.

Board 2 must associate with a Wi-Fi access point to reach the cloud, and **the access point
determines Board 2's channel**. Board 2 cannot choose it. The channel is therefore a value
that Board 2 *discovers at runtime and reports*, and Board 1 must be pinned to that value
manually.

Two consequences follow directly:

1. **Board 1 must not associate with the access point.** If it did, it would negotiate its
   own channel and DHCP lease for no benefit, and the two boards could independently drift
   onto different channels whenever the router moved either of them. Station mode without
   association gives Board 1 a working radio and full manual control of its channel.
2. **The upload order is fixed.** Board 2's firmware must run first, because it is the only
   way to learn the channel. Only then can Board 1 be configured and flashed.

In testing, Board 2 associated on **channel 1** and obtained IP `10.33.x.x`. Board 1 was
configured with `ESPNOW_CHANNEL = 1` and confirmed the setting by reading it back:

```
[NODE] channel requested=1 actual=1
```

The read-back exists because a silently failed channel set produces the project's worst
failure mode — sends that appear to be queued successfully but that nothing can ever hear.

### 4.3 Why two sensors

Board 1 alone would prove only that a radio link works. Board 2's local sensor is what makes
the gateway do what a real gateway does: contribute its own data, merge it with data arriving
from the field, and present a single coherent view upstream. That merge is the aggregation
the project is about, and it is only observable because there are two independent sources.

---

## 5. Packet design

### 5.1 Structure

```c
#pragma pack(push, 1)
typedef struct {
  uint8_t  version;        // protocol version = 1
  uint8_t  msg_type;       // 1 = sensor data
  uint8_t  src_id;         // 1 = Board 1
  uint8_t  dst_id;         // 0 = root/gateway
  uint32_t boot_id;        // randomised once per power-up
  uint32_t seq;            // monotonic within one boot
  uint8_t  ttl;            // 3, carried but never decremented
  uint8_t  hop_count;      // 0
  float    temperature_c;
  float    humidity_pct;
  uint32_t uptime_ms;      // sender's millis()
} mesh_packet_t;
#pragma pack(pop)
static_assert(sizeof(mesh_packet_t) == 26, "layout changed");
```

26 bytes against an ESP-NOW payload limit of 250. `#pragma pack(1)` removes compiler padding
so the layout is deterministic.

