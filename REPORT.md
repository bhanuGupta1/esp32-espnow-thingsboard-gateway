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
