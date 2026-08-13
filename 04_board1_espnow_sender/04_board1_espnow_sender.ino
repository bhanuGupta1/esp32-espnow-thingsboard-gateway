/*
 * 04_board1_espnow_sender - Board 1 (Remote Sensor Node), ESP-NOW transmitter
 *
 * Stage 4 of the P1 project. Board 1 reads its own DHT11 and unicasts the reading
 * to Board 2 over ESP-NOW. It deliberately never joins the Wi-Fi access point.
 *
 * Board:  ESP32 Dev Module      (FQBN esp32:esp32:esp32)
 * Serial: 115200
 * Sensor: DHT11 on GPIO4 (silkscreen D4)
 *
 * Why Board 1 must not join the access point
 * ------------------------------------------
 * An ESP32 has one radio, therefore one channel at a time. ESP-NOW frames are
 * only heard by a receiver sitting on the same channel. Board 2 joins the access
 * point for its cloud connection, and the access point dictates Board 2's
 * channel. Board 1 therefore has to be pinned to that same channel by hand. If
 * Board 1 also associated with the access point, it would negotiate its own
 * channel and DHCP lease for no benefit, and the two boards could drift apart
 * whenever the router moved either of them. Station mode without association
 * gives Board 1 a working radio and full manual control of the channel.
 *
 * Upload this to BOARD 1, not Board 2.
 */

#include <WiFi.h>
#include <esp_wifi.h>
#include <esp_now.h>
#include "DHT.h"

// ===========================================================================
// CONFIG - the two values below MUST be replaced before this sketch will work
// ===========================================================================

// Board 2's station MAC, as reported by sketch 03 and confirmed by esptool.
static uint8_t GATEWAY_MAC[6] = { 0x44, 0x1D, 0x64, 0xF4, 0xF1, 0xC8 };

// Confirmed: sketch 05 reported "ACTIVE 2.4 GHz CHANNEL = 1" after Board 2
// associated with eduroam. This must match exactly, and it is not permanent --
// eduroam has access points on channels 1, 6 and 11, so if Board 2 ever
// associates with a different one this value has to be updated and re-uploaded.
static const uint8_t ESPNOW_CHANNEL = 1;

// How often a reading is transmitted.
static const uint32_t SEND_INTERVAL_MS = 5000;

// Demonstration aid. Set to 1 to transmit every reading twice with an identical
// sequence number, which lets the gateway prove that its duplicate detection
// works. Leave at 0 for normal operation.
#define SEND_DUPLICATE_FOR_DEMO 0

// ===========================================================================
// Sensor
// ===========================================================================

static const uint8_t DHT_PIN  = 4;  // GPIO4, silkscreen D4
static const uint8_t DHT_KIND = DHT11;

DHT dht(DHT_PIN, DHT_KIND);

// ===========================================================================
// Mesh packet
// ===========================================================================
//
// This struct is duplicated verbatim in 05_board2_gateway_cloud.ino. Arduino
// sketches are separate compilation units with no shared header mechanism, so
// there is no way to include it from one place. The static_assert below exists
// because a silent layout difference between the two copies would present as
// "the gateway rejects every single packet on length", which is a thoroughly
// unpleasant thing to debug. If you edit this struct, edit both copies and
// update both assertions.
//
// ttl and hop_count are carried but not acted on. In a one-hop root/node
// topology there is nothing to forward to. They are here so the packet format
// does not have to change if the network ever grows a second hop.

static const uint8_t PROTO_VERSION   = 1;
