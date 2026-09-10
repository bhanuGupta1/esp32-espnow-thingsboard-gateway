"""Write speaker notes into each slide of the presentation.

Notes are what the presenter says, not a second copy of the slide. Short for
slides that carry themselves; longer for the two diagrams, the security slide
and the live hardware section, where the explanation is the content.
"""

import io
from pptx import Presentation

NOTES = {
1: """~15 s. Do not read the slide.

SAY: "Project one. Two ESP32 boards. One of them has no internet connection at
all, and its readings still reach the cloud - because the other one carries
them for it."

Then move on. The title slide is not where marks are.""",

2: """~40 s.

SAY: "Imagine a sensor somewhere with no Wi-Fi - a basement, a field, a corner
of a building. Connecting it properly is expensive. Every device needs its own
network password and its own setup, and joining Wi-Fi burns battery for several
seconds before a single reading is sent. So we flipped it. One device does the
connecting. The others talk to it cheaply over short-range radio."

IF ASKED why joining is expensive: scan every channel for beacons, authenticate
against the university RADIUS server, associate, then request an IP by DHCP -
all before one useful byte moves. On battery the radio is the largest draw in
the device.""",

3: """~30 s. Say the limitation FIRST, before anyone asks.

SAY: "Two ESP32 boards, each with a temperature and humidity sensor. Board 1
measures and sends by radio. Board 2 listens, adds its own reading, and
publishes both to the cloud."

THEN: "With only two boards this is one hop - one sender, one receiver. We
designed the message so a third board could pass it along, but nothing is ever
actually forwarded here. It is mesh-ready, not a mesh."

Volunteering your own limits reads as confidence. Being caught out on them does
not.

BACKUP: ESP32-D0WD-V3, dual core 240 MHz, 520 KB RAM, 4 MB flash, one 2.4 GHz
radio. DHT11: 0-50 C plus/minus 2, 20-90 % RH plus/minus 5, 1 Hz max sample
rate. Substituted for the BMP280 in the brief - documented in the report.""",

4: """~1 minute. This is your strongest slide. Point at the middle column first.

SAY: "Three stages - the sensor, the middleman, the cloud. The one in the middle
is on both networks at the same time: the radio network and the Wi-Fi. That is
the whole trick. It holds both sets of keys, so Board 1 reaches the internet
without ever joining it."

THEN WALK THE THREE ARROWS:
  Orange  - the radio between the boards. Dashed, because there is no wire.
  Green   - data going up to the cloud.
  Purple  - instructions coming back down.

THE LINE WORTH MEMORISING:
  "Green means we can watch it. Purple means we can control it."

WHY THREE COLUMNS: the diagram is drawn as columns so the single crossing point
is obvious. That crossing point is the entire argument of the project.

THE THEORY UNDERNEATH: networks are built in layers. ESP-NOW works at the link
layer - no IP address, no routing, no concept of "somewhere else". It can only
reach a radio it can physically hear. MQTT works at the application layer, on
top of TCP and IP. Because the two protocols sit at different layers, one device
can bridge them. A bridge between layers is what the word "gateway" means.

IF ASKED why two arrows for MQTT: because that is the difference between a
device you can watch and a device you can operate. One connection, two
directions.

FOOTNOTES ON THE SLIDE protect you: the access point chooses the channel, and
ttl and hop_count exist but nothing is ever forwarded.""",

5: """~40 s. The circuit diagram answers a different question from the block
diagram: block is what moves, circuit is which pin connects to which.

SAY: "Three wires per board - power, ground, and data. Identical on both boards
apart from which pin the data goes into: GPIO4 on one, GPIO5 on the other.
Notice there is no wire between the two boards. Separate USB supplies, separate
grounds. Nothing crosses between them except radio."

