# P1 Report — structure and evidence map

A skeleton to write into. Each section lists what belongs there and which evidence file
backs it up. The analysis and discussion are yours to write; this maps out where the
material goes and what you already have to support it.

All evidence lives in `evidence/`. ThingsBoard screenshots are the four images captured
from the dashboard and device pages.

---

## 1. Introduction

- What the system does, in three or four sentences.
- Two ESP32 boards. Board 1 measures and transmits; Board 2 measures, receives, merges,
  and publishes to the cloud.
- State the scope honestly up front: a **two-node ESP-NOW prototype with a mesh-ready
  packet design**, not a demonstrated multi-hop mesh.

**Evidence:** none needed. Set expectations here so section 9 is not a surprise.

---

## 2. Hardware

- Component list: 2 × ESP32 DevKit, 2 × DHT11, 2 × breadboards, jumper wires, USB cables.
- Wiring tables for both boards (copy from `README.md` §2).
- Note the safety constraints observed: nothing on `VIN`/`EN`, 3.3 V only, boards straddle
  the breadboard centre gap, no wire between the two boards.

**Evidence:**
- `photo_02_wiring_detail_dht11.jpeg` — wire colours, DHT11 module, board straddling the gap
- `photo_03_board_on_breadboard.jpeg` — pin labels legible
- `photo_01_both_boards_no_wire.jpeg` — both boards, separately powered, nothing between them

Lead with `photo_01`. It is the only artefact that physically proves the link is wireless;
every other piece of evidence is a number on a screen.

---

## 3. Hardware substitution: DHT11 instead of BMP280

State this plainly rather than burying it.

- The brief specified BMP280 (pressure + temperature). The available hardware was DHT11.
- Measured quantities are therefore **temperature and relative humidity**. No pressure is
  measured anywhere in this project.
- Consequences: DHT11 is a single-wire bit-banged protocol, not I²C. Resolution is roughly
  ±2 °C and ±5 % RH, and the part must not be read faster than once per second.
- What is unaffected: ESP-NOW, addressing, deduplication, aggregation, MQTT, dashboard.

**Your analysis:** did the substitution weaken the demonstration? Argue it either way, but
argue it — the marker will be looking for whether you noticed it mattered.

---

## 4. Architecture

- Diagram: Board 1 → ESP-NOW → Board 2 → MQTT → ThingsBoard. Copy the ASCII diagram from
  `README.md` §5 or redraw it.
- Explain the roles: node (`src_id = 1`) and root/gateway (`dst_id = 0`).
- **The single-radio constraint.** This is the most important design fact in the project.
  An ESP32 has one radio and therefore one channel. Board 2 must join the access point for
  cloud access, and the access point dictates its channel. Board 2 therefore *discovers*
  its channel; Board 1 is pinned to that value by hand. This is why the upload order is
  Board 2 first.

**Evidence:**
- `02_gateway_boot_channel.txt` — `ACTIVE 2.4 GHz CHANNEL = 1`, discovered at runtime
- `03_node_boot_and_send.txt` — `channel requested=1 actual=1`, read back to confirm

**Your analysis:** what would break if Board 1 also associated with the access point?
