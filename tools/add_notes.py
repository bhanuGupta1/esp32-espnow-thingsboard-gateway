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

WHY THE PINS DIFFER: they were wired at different times and nothing required
them to match. That is the honest answer - do not invent a reason.

IF ASKED where the pull-up resistor is: "These are three-pin breakout modules -
the resistor is already on the module. A bare DHT11 would need about 10 k on the
data line."

IF ASKED about the dashed line: that is ESP-NOW, encrypted with a shared key
pair. It is drawn dashed precisely because it is not a wire.""",

6: """~45 s. This slide shows engineering judgement rather than coding.

SAY: "A radio can only listen on one channel at a time. Board 2 has to join the
campus Wi-Fi to reach the cloud, and the Wi-Fi network decides which channel
that is. We do not get to pick it - we find out at runtime and tell Board 1 to
match. That decides the whole setup order: you cannot configure Board 1 until
Board 2 tells you where it landed."

THEN THE HONEST PART: "It also means that if the Wi-Fi moves us to a different
channel, our link breaks silently. Wi-Fi and the cloud still look perfectly
healthy - only the radio link is dead. It happened three times during
development, so we check before every demonstration."

WHY IT IS SILENT: every indicator a casual observer checks still passes. The
gateway keeps publishing its own sensor. Only the node's data stops.

BACKUP: eduroam runs access points on channels 1, 6 and 11. We observed the
gateway on all three.""",

7: """~30 s.

SAY: "Every message is 26 bytes. It carries a version, who it is from and to, a
sequence number, and the two readings. Small on purpose - the radio protocol
allows 250 bytes, and we use 26."

WHY VERSION AND TYPE: so the format can change later without both boards
silently disagreeing about what the bytes mean.

BACKUP: a compile-time assertion locks the structure at exactly 26 bytes, so the
two sketches cannot drift apart without the build failing.""",

8: """~45 s. This is a genuinely subtle piece of design - take the time.

SAY: "Every message is numbered so we can spot repeats. But each board also
picks a random ID when it powers on, and that part is essential."

THEN THE WHY: "Without it, a board restarting looks exactly like an attacker
replaying old messages. The numbers start low again, we would reject every one
of them, and the board would never come back - and nothing would look broken."

THREE CASES the logic distinguishes:
  new packet     - accept
  duplicate      - reject
  gap (loss)     - accept, do not wait

A jump forward is a gap, not a duplicate. If we demanded consecutive numbers we
would deadlock on the first lost packet, waiting forever for something that is
never coming.

BACKUP: key is the triple (src_id, boot_id, seq). The comparison is wrap-aware -
unsigned subtraction then a signed compare - so it stays correct when a 32-bit
counter overflows.""",

9: """~90 seconds. Worth 25 marks. Slow down. Tell it as a story.

SAY: "At first, anyone with a matching radio nearby could send us a fake
reading. The message says who it is from, but that is just a claim - anyone can
write anything in that field."

"Our first fix was to check the sender's hardware address. Someone reviewed it
and pointed out the flaw straight away: an attacker can simply set that address
to whatever they like. We were checking a value the attacker controls. That is a
name badge, not a passport."

"So we encrypted the link instead. Both boards share a key. Now a message only
works if the sender actually has that key. That is the difference between
claiming who you are and proving it."

THEN CLOSE THE LOOP HONESTLY, before they ask:
"The cloud connection is still unencrypted - the access token crosses in plain
text. That is the most serious weakness left, and the fix is TLS on port 8883."

THE RULE UNDERNEATH IT: you cannot authenticate using a value the attacker
supplies. That is the whole lesson and it generalises far beyond this project.

WHAT THE ATTACK ACTUALLY DID: not a wrong temperature on a dashboard. A forged
packet carrying a very high sequence number advances the duplicate-detection
baseline, and after that every genuine packet from the real sensor is rejected
as a duplicate until the board reboots. One forged frame silences the real
