#include <SoftwareSerial.h>
#include <stdlib.h>
#include <string.h>
#include "config.h"
#include "fdx_b_parser.h"
#include "rdm6300_parser.h"
#include "feeder_fsm.h"
#include "servo_hw.h"
#include "tag_store.h"

SoftwareSerial rfidSerial(PIN_RFID_RX, PIN_RFID_TX_UNUSED);
#if RFID_PROTOCOL_RDM6300
Rdm6300Parser parser;
#else
FdxBParser parser;
#endif
TagStore store;
ServoHw servo;
FeederFsm fsm;

// Debounced button state
bool btnStable = HIGH;
bool btnLastRaw = HIGH;
uint32_t btnLastEdgeMs = 0;
uint32_t btnPressStartMs = 0;
bool btnLearnFired = false;
bool btnClearFired = false;

// Serial CLI input buffer
char cliBuf[48];
uint8_t cliLen = 0;

void printTag(uint16_t country, uint64_t id) {
  char buf[24];
  uint32_t hi = static_cast<uint32_t>(id / 1000000000ULL);
  uint32_t lo = static_cast<uint32_t>(id % 1000000000ULL);
  if (hi > 0) {
    snprintf(buf, sizeof(buf), "%u-%lu%09lu", country,
             static_cast<unsigned long>(hi), static_cast<unsigned long>(lo));
  } else {
    snprintf(buf, sizeof(buf), "%u-%lu", country, static_cast<unsigned long>(lo));
  }
  Serial.print(buf);
}

void printHelp() {
  Serial.println(F("Commands: status | list | open | close | clear | cal closed <us> | cal open <us>"));
}

void printStatus() {
  const StoreData& d = store.data();
  Serial.print(F("State="));
  Serial.print(static_cast<uint8_t>(fsm.state()));
  Serial.print(F(" Tags="));
  Serial.print(d.count);
  Serial.print(F(" ClosedUs="));
  Serial.print(d.servo_closed_us);
  Serial.print(F(" OpenUs="));
  Serial.println(d.servo_open_us);
}

void printTags() {
  const StoreData& d = store.data();
  Serial.print(F("Saved tags ("));
  Serial.print(d.count);
  Serial.println(F("):"));
  for (uint8_t i = 0; i < d.count; ++i) {
    Serial.print(F("  ["));
    Serial.print(i);
    Serial.print(F("] "));
    printTag(d.tags[i].country, d.tags[i].id);
    Serial.println();
  }
}

void handleCliLine(char* line, bool& injectManualOpen) {
  if (strcmp(line, "help") == 0) {
    printHelp();
  } else if (strcmp(line, "status") == 0) {
    printStatus();
  } else if (strcmp(line, "list") == 0) {
    printTags();
  } else if (strcmp(line, "open") == 0) {
    if (fsm.state() == FeederState::CLOSED) injectManualOpen = true;
  } else if (strcmp(line, "close") == 0) {
    if (fsm.state() == FeederState::OPEN || fsm.state() == FeederState::OPENING) {
      injectManualOpen = true;
    }
  } else if (strcmp(line, "clear") == 0) {
    store.clearTags();
    store.save();
    Serial.println(F("Cleared all saved tags."));
  } else if (strncmp(line, "cal closed ", 11) == 0) {
    uint16_t us = static_cast<uint16_t>(atoi(line + 11));
    store.setCalibration(us, store.data().servo_open_us);
    store.save();
    fsm.setCalibration(store.data().servo_closed_us, store.data().servo_open_us);
    servo.attach();
    servo.writeMicroseconds(store.data().servo_closed_us);
    delay(350);
    servo.detach();
    Serial.print(F("Saved closed="));
    Serial.println(store.data().servo_closed_us);
  } else if (strncmp(line, "cal open ", 9) == 0) {
    uint16_t us = static_cast<uint16_t>(atoi(line + 9));
    store.setCalibration(store.data().servo_closed_us, us);
    store.save();
    fsm.setCalibration(store.data().servo_closed_us, store.data().servo_open_us);
    servo.attach();
    servo.writeMicroseconds(store.data().servo_open_us);
    delay(350);
    servo.detach();
    Serial.print(F("Saved open="));
    Serial.println(store.data().servo_open_us);
  } else if (line[0] != '\0') {
    printHelp();
  }
}

void updateButton(uint32_t nowMs, bool& outShort, bool& outLearn) {
  bool raw = digitalRead(PIN_BTN);
  if (raw != btnLastRaw) {
    btnLastRaw = raw;
    btnLastEdgeMs = nowMs;
  }
  if ((nowMs - btnLastEdgeMs) < BTN_DEBOUNCE_MS) return;

  if (raw != btnStable) {
    btnStable = raw;
    if (btnStable == LOW) {
      btnPressStartMs = nowMs;
      btnLearnFired = false;
      btnClearFired = false;
    } else if (!btnLearnFired && !btnClearFired) {
      outShort = true;
    }
  } else if (btnStable == LOW) {
    uint32_t held = nowMs - btnPressStartMs;
    if (!btnLearnFired && held >= BTN_LEARN_HOLD_MS) {
      btnLearnFired = true;
      outLearn = true;
    }
    if (!btnClearFired && held >= BTN_CLEAR_HOLD_MS) {
      btnClearFired = true;
      store.clearTags();
      store.save();
      fsm.forceClosed(nowMs);
      Serial.println(F("Factory tag reset (10s hold)."));
    }
  }
}

void updateStatusLed(uint32_t nowMs, FeederState st) {
  bool on = false;
  switch (st) {
    case FeederState::CLOSED:     on = ((nowMs % 3000UL) < 60UL); break;   // Heartbeat
    case FeederState::LEARN_WAIT: on = ((nowMs % 250UL) < 125UL); break;   // Fast blink
    case FeederState::OPENING:
    case FeederState::CLOSING:    on = ((nowMs % 500UL) < 250UL); break;   // Medium blink
    case FeederState::OPEN:       on = true; break;                        // Solid ON
  }
  digitalWrite(PIN_LED, on ? HIGH : LOW);
}

void setup() {
  Serial.begin(115200);
  rfidSerial.begin(9600);  // Reads WL-134 9600 8N2 cleanly

  pinMode(PIN_BTN, INPUT_PULLUP);
  pinMode(PIN_IR_SENSOR, INPUT_PULLUP);
  pinMode(PIN_LED, OUTPUT);
  pinMode(PIN_RFID_RST, OUTPUT);
  digitalWrite(PIN_RFID_RST, HIGH);  // Keep WL-134 out of reset

  store.begin();
  fsm.setCalibration(store.data().servo_closed_us, store.data().servo_open_us);

  // Move gently to closed position on power-up, then detach PWM
  servo.begin(store.data().servo_closed_us);
  servo.attach();
  delay(SERVO_SETTLE_MS);
  servo.detach();

  Serial.println(F("RFID Dog Lid ready. Type 'help' for CLI."));
  printStatus();
}

void loop() {
  uint32_t nowMs = millis();

  // 1. Poll WL-134 serial bytes
  RfidTag tag{};
  bool validTag = false;
  bool authorizedTag = false;
  while (rfidSerial.available() > 0) {
    uint8_t b = static_cast<uint8_t>(rfidSerial.read());
    if (parser.feed(b, tag)) {
      validTag = true;
      authorizedTag = store.isAuthorized(tag.country, tag.id);
      Serial.print(F("RFID: "));
      printTag(tag.country, tag.id);
      Serial.println(authorizedTag ? F(" [AUTH]") : F(" [UNKNOWN]"));
    }
  }

  // 2. Poll button & Serial CLI
  bool btnShort = false;
  bool btnLearn = false;
  updateButton(nowMs, btnShort, btnLearn);

  while (Serial.available() > 0) {
    char c = static_cast<char>(Serial.read());
    if (c == '\r' || c == '\n') {
      cliBuf[cliLen] = '\0';
      handleCliLine(cliBuf, btnShort);
      cliLen = 0;
    } else if (static_cast<size_t>(cliLen) + 1 < sizeof(cliBuf)) {
      cliBuf[cliLen++] = c;
    }
  }

  // 3. Read optional IR anti-pinch break-beam sensor
  bool irBlocked = ENABLE_IR_SAFETY && (digitalRead(PIN_IR_SENSOR) == LOW);

  // 4. Advance FSM and drive servo hardware
  FsmOutputs out = fsm.step({nowMs, validTag, authorizedTag, irBlocked, btnShort, btnLearn});

  if (out.save_scanned_tag && validTag) {
    if (store.addTag(tag.country, tag.id)) {
      store.save();
      Serial.print(F("LEARNED tag: "));
      printTag(tag.country, tag.id);
      Serial.println();
    } else {
      Serial.println(F("Tag store full (max 4). Clear via CLI or 10s button hold."));
    }
  }

  if (out.servo_active) {
    if (!servo.isAttached()) servo.attach();
    servo.writeMicroseconds(out.servo_us);
  } else if (servo.isAttached()) {
    servo.detach();
  }

  updateStatusLed(nowMs, out.state);
}
