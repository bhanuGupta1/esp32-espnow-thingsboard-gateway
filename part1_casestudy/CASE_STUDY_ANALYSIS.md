# Case Study Analysis — Project 1

## ESP-NOW Sensor Mesh with Cloud Bridge: A Technical and Architectural Evaluation

**IA736001 Internet of Things and Cloud Computing**
**Block 3, 2026**

**Student:** [ your name ]
**Student ID:** [ your ID ]
**Cohort:** [ cohort number ]
**Lecturer:** Dr Senaka Amarakeerthi

---

> **BEFORE SUBMITTING — read this and delete it.**
>
> Three things in this document are yours and cannot be supplied for you:
>
> 1. **Every passage marked `[ AUTHENTICITY — … ]`.** The brief has a section titled
>    *Authenticity Requirements* asking for your own prior hands-on experience, what you
>    learned, which concepts you found hardest, and insights from your own background. Those
>    are statements about you. Write them yourself.
> 2. **Verify every reference in §7.** They are drawn from standard, well-known literature in
>    this field, but you must locate and check each one before submitting. Citing a source you
>    have not seen is academic misconduct regardless of who drafted the list.
> 3. **The AI disclosure.** The brief requires it and directs you to the Responsible Use of AI
>    guidelines. Follow them exactly.
>
> This is an **individual** assessment (40%). Your project partner cannot write it for you and
> you cannot write theirs.

---

## 1. Executive Summary

Project 1 specifies a two-board ESP32 sensor network in which one node samples environmental
conditions and transmits them wirelessly to a second board that aggregates the readings with
its own and forwards the combined result to a cloud platform. This report analyses that
system as implemented: two ESP32-D0WD-V3 development boards, each with a DHT11 temperature
and humidity sensor, communicating over ESP-NOW, with the gateway publishing merged telemetry
to ThingsBoard over MQTT.

The architecture is a three-tier arrangement — sensing node, edge gateway, cloud platform —
that is characteristic of constrained IoT deployments. The defining technical constraint is
that an ESP32 has a single 2.4 GHz radio and can therefore occupy only one channel at a time.
Because the gateway must associate with an access point to reach the cloud, and the access
point dictates the channel, the operating channel is a value the system *discovers at runtime*
rather than one the designer selects. This single fact determines the commissioning order, the
node's deliberate refusal to associate with any access point, and the principal fragility of
the deployment.

The cloud tier uses ThingsBoard, a Platform-as-a-Service offering that supplies device
registry, time-series ingestion, a rule engine and dashboards without requiring the developer
to provision compute or storage. Telemetry travels as JSON over MQTT on port 1883, with a
per-device access token presented as the MQTT username.

The principal findings are three. First, edge aggregation delivers a material reduction in
cloud traffic: two 26-byte frames every five seconds are consolidated into one approximately
230-byte publish every ten seconds, and the gateway continues to hold last-known values when
the remote node falls silent. Second, the deduplication scheme — keyed on source identifier,
a random per-boot session identifier, and a sequence number — correctly distinguishes a node
restart from a replayed packet, which a naive sequence check cannot. Third, and most
significantly, the security posture is inadequate for deployment: ESP-NOW frames are
unencrypted and senders are not cryptographically authenticated, so a forged frame carrying a
high sequence number can advance the deduplication baseline and suppress all legitimate
traffic from the genuine node until it reboots. This is a denial of service achieved through
the integrity mechanism itself.

The recommendations that follow prioritise ESP-NOW link encryption with pre-shared keys, TLS
transport for MQTT, and runtime credential provisioning in place of compile-time embedding.

*(≈ 390 words)*

---

## 2. Technical Architecture Analysis

![System architecture](figures/fig1_architecture.png)

**Figure 1** — System architecture. Three tiers, two trust domains, and a single radio per
board.

### 2.1 Cloud infrastructure models

The deployment uses **Platform as a Service**. ThingsBoard supplies device management,
time-series persistence, a rule engine and a dashboard framework as a managed service; no
