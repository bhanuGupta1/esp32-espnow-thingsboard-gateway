# Voiceover script — `evidence/P1_demo_cloud_and_hardware.mp4`

Timed against the assembled video, which runs **1:20.9**. Each block gives the window it has
to fit in and a word count. Read at a normal pace, around 2.5 words a second, and you will
land inside every window with room to breathe.

Record it in one take if you can. Pauses between blocks are fine — silence over a card looks
deliberate, a rushed sentence does not.

---

## 0:00 – 0:05 · Title card *(12 words, ~5 s)*

> Project one: an ESP-NOW sensor mesh with a cloud bridge, built on two ESP32 boards.

---

## 0:05 – 0:20 · Your hardware clip *(37 words, ~15 s)*

> These are the two boards. Each has its own DHT11 sensor and its own USB power, and there is
> no wire between them. Board one never joins Wi-Fi at all — the only link is 2.4 gigahertz
> radio.

*Pause on the last sentence; it is the claim the whole project rests on.*

---

## 0:20 – 0:24 · Cloud section card *(11 words, ~4 s)*

> Board two joins eduroam and publishes both sensors to ThingsBoard over MQTT.

---

## 0:24 – 0:57 · Captioned walkthrough *(80 words, ~33 s)*

> The gateway is online. Node one communication age is counting in milliseconds, which means
> Board one is reaching it right now over the radio.
>
> The gateway also reads its own sensor, so two sources are merged at the edge before anything
> leaves the network.
>
> Now the other direction. Pressing this button sends an RPC down to the device. The publish
> interval changes from ten seconds to two, and the device reports that change back in its own
> telemetry — so the round trip is confirmed at both ends.
>
> The node keys come from a board with no network connection of its own.

---
