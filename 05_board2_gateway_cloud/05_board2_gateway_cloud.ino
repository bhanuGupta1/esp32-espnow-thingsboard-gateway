/*
 * 05_board2_gateway_cloud - Board 2 (Root Gateway + Local Sensor)
 *
 * Stage 5 of the P1 project, and the sketch that runs during the demonstration.
 * Board 2 does four jobs at once:
 *
 *   1. joins the 2.4 GHz access point, which is what gives it a cloud path
 *   2. receives ESP-NOW sensor packets from Board 1 and deduplicates them
 *   3. reads its own local DHT11
 *   4. merges local and remote readings into one JSON payload and publishes it
 *      to ThingsBoard over MQTT
 *
 * Board:  ESP32 Dev Module      (FQBN esp32:esp32:esp32)
 * Serial: 115200
 * Sensor: DHT11 on GPIO5 (silkscreen D5)
 *
 * Order of operations matters
 * ---------------------------
 * Wi-Fi is brought up FIRST, then ESP-NOW. An ESP32 has one radio and therefore
 * one channel. Once the station associates, the access point owns that channel
 * and it cannot be overridden without dropping the connection. So the channel is
 * a value this sketch DISCOVERS and reports, not one it chooses. Whatever
 * channel it prints must be typed into sketch 04 on Board 1.
 *
 * Copy secrets.example.h to secrets.h in this folder and fill it in before
 * uploading. secrets.h is gitignored.
 *
 * Upload this to BOARD 2, not Board 1.
 */

#include <WiFi.h>
#include <esp_wifi.h>
#include <esp_now.h>
#include <PubSubClient.h>
#include <stdarg.h>
#include "DHT.h"
#include "secrets.h"

// ===========================================================================
// CONFIG
// ===========================================================================

static const uint8_t  DHT_PIN                = 5;      // GPIO5, silkscreen D5
static const uint8_t  DHT_KIND               = DHT11;

static const uint32_t LOCAL_READ_INTERVAL_MS = 2000;   // DHT11 needs >= 1000 ms
static const uint32_t PUBLISH_INTERVAL_MS    = 10000;  // MQTT telemetry cadence
static const uint32_t NODE_STALE_TIMEOUT_MS  = 20000;  // Board 1 declared offline after this

static const uint32_t WIFI_RETRY_MS          = 5000;
static const uint32_t MQTT_RETRY_MS          = 5000;
static const uint32_t WIFI_BOOT_TIMEOUT_MS   = 30000;

// MQTT. ThingsBoard uses the device access token as the username and an empty
// password. Port 1883 is plain MQTT, which is what the classroom setup uses.
static const uint16_t MQTT_PORT  = 1883;
static const char    *MQTT_TOPIC = "v1/devices/me/telemetry";

// Plausibility bounds for incoming sensor values. Deliberately wider than the
// DHT11's own rated range so a cold room or a dry day is not rejected as
// corrupt. Tighten these if you want stricter validation.
static const float TEMP_MIN_C   = -40.0f;
static const float TEMP_MAX_C   =  80.0f;
static const float HUM_MIN_PCT  =   0.0f;
static const float HUM_MAX_PCT  = 100.0f;

// Guard against isDuplicate() being reduced to a stub again. While this is 0 the
// sketch prints a warning at boot, because a stub accepts every packet and
// duplicate_count would never move off zero.
#define DEDUP_IMPLEMENTED 1

// ===========================================================================
// Mesh packet - MUST stay byte-identical to the copy in sketch 04
// ===========================================================================

static const uint8_t PROTO_VERSION   = 1;
static const uint8_t MSG_SENSOR_DATA = 1;
static const uint8_t NODE_ID         = 1;  // Board 1
static const uint8_t ROOT_ID         = 0;  // this board

#pragma pack(push, 1)
typedef struct {
  uint8_t  version;
  uint8_t  msg_type;
  uint8_t  src_id;
  uint8_t  dst_id;
  uint32_t boot_id;
  uint32_t seq;
