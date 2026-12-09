#pragma once
#include <stdint.h>

// Hardware pin assignments matching the KiCad carrier PCB (rfid_dog_lid)
constexpr uint8_t PIN_BTN             = 2;  // Tactile Learn / Manual Open button (active LOW)
constexpr uint8_t PIN_RFID_TX_UNUSED  = 3;  // Unused SoftwareSerial TX pin
constexpr uint8_t PIN_RFID_RX         = 4;  // WL-134 TX -> Arduino D4 via 1k resistor
constexpr uint8_t PIN_RFID_RST        = 5;  // WL-134 RST (active LOW; keep HIGH)
constexpr uint8_t PIN_LED             = 6;  // Status LED via 330 ohm resistor
constexpr uint8_t PIN_IR_SENSOR       = 7;  // Optional IR break-beam sensor (active LOW)
constexpr uint8_t PIN_SERVO           = 9;  // Hardware Timer1 PWM output (OC1A)

// Default servo pulse limits in microseconds (calibrated via Serial Monitor)
constexpr uint16_t DEFAULT_SERVO_CLOSED_US = 850;
constexpr uint16_t DEFAULT_SERVO_OPEN_US   = 2150;
constexpr uint16_t SERVO_MIN_US            = 500;
constexpr uint16_t SERVO_MAX_US            = 2500;

// Motion & safety timings (milliseconds)
constexpr uint32_t OPEN_DURATION_MS  = 1800;   // Smooth lid opening travel time
constexpr uint32_t CLOSE_DURATION_MS = 2400;   // Gentle anti-pinch closing travel time
constexpr uint32_t SERVO_SETTLE_MS   = 350;    // Hold PWM briefly after move, then detach
constexpr uint32_t GRACE_OPEN_MS     = 5000;   // Stay open 5s after last dog/IR detection
constexpr uint32_t MAX_IR_HOLD_MS    = 30000;  // Safety cap on IR-only hold without RFID
constexpr uint32_t LEARN_TIMEOUT_MS  = 15000;  // Learn mode timeout if no tag scanned

// Button hold thresholds (milliseconds)
constexpr uint32_t BTN_DEBOUNCE_MS   = 35;
constexpr uint32_t BTN_LEARN_HOLD_MS = 3000;   // Hold 3s to enter Learn mode
constexpr uint32_t BTN_CLEAR_HOLD_MS = 10000;  // Hold 10s to erase all saved tags

// RFID reader protocol selection:
//   1 = RDM6300 (125 kHz EM4100 collar tags, 14-byte 9600 8N1) [default]
//   0 = WL-134  (134.2 kHz FDX-B microchips, 30-byte 9600 8N2)
#define RFID_PROTOCOL_RDM6300 1

// Set to true if an optional 5V IR break-beam safety sensor is plugged into J_IR
constexpr bool ENABLE_IR_SAFETY = false;

// Maximum authorized tags saved in EEPROM (e.g., microchip + backup collar tag)
constexpr uint8_t MAX_SAVED_TAGS = 4;
