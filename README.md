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

