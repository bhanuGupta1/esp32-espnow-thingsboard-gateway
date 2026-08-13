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
  uint8_t  ttl;
  uint8_t  hop_count;
  float    temperature_c;
  float    humidity_pct;
  uint32_t uptime_ms;
} mesh_packet_t;
#pragma pack(pop)

static_assert(sizeof(mesh_packet_t) == 26, "mesh_packet_t layout changed, update sketch 04 to match");

// What actually travels through the queue: the validated packet plus the MAC it
// arrived from, so the log line can name the sender.
typedef struct {
  mesh_packet_t pkt;
  uint8_t       src_mac[6];
} rx_item_t;

// ===========================================================================
// State
// ===========================================================================

DHT dht(DHT_PIN, DHT_KIND);

WiFiClient   netClient;
PubSubClient mqtt(netClient);

static char     mqttClientId[32] = {0};

// The channel the access point put us on. Board 1 must be pinned to this.
static uint8_t  espnowChannel  = 0;

// Handoff from the ESP-NOW receive callback to loop(). A FreeRTOS queue is used
// rather than a shared struct plus a flag because the callback runs in the Wi-Fi
// task while loop() runs in the Arduino task. The queue gives correct
// cross-task handoff without hand-rolled locking, and its small depth absorbs a
// burst without dropping anything.
static QueueHandle_t rxQueue = nullptr;

// Written by the callback, read by loop(). Single writer, so a plain volatile
// counter is sufficient here.
static volatile uint32_t rxInvalidCount   = 0;
static volatile uint32_t rxQueueFullCount = 0;

// Telemetry counters.
static uint32_t espnowReceivedCount = 0;  // packets that passed validation
static uint32_t duplicateCount      = 0;  // of those, rejected as duplicates

// Last known good remote reading. Kept after Board 1 goes offline so dashboard
// widgets do not blank out; node1_online carries the truth about freshness.
static bool     node1HaveEver  = false;
static float    node1T         = 0.0f;
static float    node1H         = 0.0f;
static uint32_t node1Seq       = 0;
static uint32_t node1LastRxMs  = 0;

// Last known good local reading, plus whether the most recent attempt worked.
static bool  localHaveEver = false;
static bool  localOk       = false;
static float localT        = 0.0f;
static float localH        = 0.0f;

// Scheduling.
static uint32_t lastLocalReadMs = 0;
static uint32_t lastPublishMs   = 0;
static uint32_t lastWifiTryMs   = 0;
static uint32_t lastMqttTryMs   = 0;
static bool     wasWifiUp       = false;

// ---------------------------------------------------------------------------
// Duplicate detection state
// ---------------------------------------------------------------------------
//
// The dedup key is (src_id, boot_id, seq). boot_id is the important part: it is
// randomised every time Board 1 powers up, so when Board 1 restarts and its
// sequence numbers drop back to 1, the gateway can tell that apart from an old
// packet being replayed. With only one remote node there is a single slot; a
// larger mesh would make this an array indexed by src_id.
typedef struct {
  bool     seen;
  uint32_t boot_id;
  uint32_t last_seq;
} remote_state_t;

static remote_state_t node1State = { false, 0, 0 };

// ===========================================================================
// Duplicate detection
// ===========================================================================
