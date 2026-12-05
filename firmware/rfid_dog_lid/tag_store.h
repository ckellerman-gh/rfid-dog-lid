#pragma once
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#include "config.h"

#ifdef ARDUINO
#include <EEPROM.h>
#endif

struct SavedTag {
  uint16_t country;
  uint64_t id;
};

struct StoreData {
  uint32_t magic;
  uint8_t version;
  uint16_t servo_closed_us;
  uint16_t servo_open_us;
  uint8_t count;
  SavedTag tags[MAX_SAVED_TAGS];
  uint8_t crc8;
};

class TagStore {
 public:
  static constexpr uint32_t kMagic = 0x5246444CU;  // "RFDL"
  static constexpr uint8_t kVersion = 1;

  TagStore() { resetDefaults(); }

  void resetDefaults() {
    memset(&data_, 0, sizeof(data_));
    data_.magic = kMagic;
    data_.version = kVersion;
    data_.servo_closed_us = DEFAULT_SERVO_CLOSED_US;
    data_.servo_open_us = DEFAULT_SERVO_OPEN_US;
    data_.count = 0;
    data_.crc8 = computeCrc(data_);
  }

  bool isAuthorized(uint16_t country, uint64_t id) const {
    for (uint8_t i = 0; i < data_.count && i < MAX_SAVED_TAGS; ++i) {
      if (data_.tags[i].country == country && data_.tags[i].id == id) {
        return true;
      }
    }
    return false;
  }

  // Returns true if added or already present; false if store is full.
  bool addTag(uint16_t country, uint64_t id) {
    if (isAuthorized(country, id)) return true;
    if (data_.count >= MAX_SAVED_TAGS) return false;
    data_.tags[data_.count].country = country;
    data_.tags[data_.count].id = id;
    ++data_.count;
    data_.crc8 = computeCrc(data_);
    return true;
  }

  void clearTags() {
    data_.count = 0;
    for (uint8_t i = 0; i < MAX_SAVED_TAGS; ++i) {
      data_.tags[i].country = 0;
      data_.tags[i].id = 0;
    }
    data_.crc8 = computeCrc(data_);
  }

  void setCalibration(uint16_t closed_us, uint16_t open_us) {
    data_.servo_closed_us = clampUs(closed_us);
    data_.servo_open_us = clampUs(open_us);
    data_.crc8 = computeCrc(data_);
  }

  const StoreData& data() const { return data_; }

  bool loadFromBytes(const StoreData& raw) {
    if (!isValid(raw)) return false;
    data_ = raw;
    return true;
  }

  StoreData snapshotForSave() {
    data_.magic = kMagic;
    data_.version = kVersion;
    data_.crc8 = computeCrc(data_);
    return data_;
  }

#ifdef ARDUINO
  void begin() {
    StoreData raw;
    EEPROM.get(0, raw);
    if (!loadFromBytes(raw)) {
      resetDefaults();
      save();
    }
  }

  void save() {
    StoreData out = snapshotForSave();
    EEPROM.put(0, out);
  }
#endif

 private:
  StoreData data_{};

  static uint16_t clampUs(uint16_t us) {
    if (us < SERVO_MIN_US) return SERVO_MIN_US;
    if (us > SERVO_MAX_US) return SERVO_MAX_US;
    return us;
  }

  static uint8_t computeCrc(const StoreData& s) {
    const uint8_t* p = reinterpret_cast<const uint8_t*>(&s);
    uint8_t crc = 0x5A;
    for (size_t i = 0; i < offsetof(StoreData, crc8); ++i) {
      crc ^= p[i];
      for (uint8_t b = 0; b < 8; ++b) {
        crc = (crc & 0x80) ? static_cast<uint8_t>((crc << 1) ^ 0x07)
                           : static_cast<uint8_t>(crc << 1);
      }
    }
    return crc;
  }

  static bool isValid(const StoreData& s) {
    return s.magic == kMagic && s.version == kVersion &&
           s.count <= MAX_SAVED_TAGS && s.crc8 == computeCrc(s);
  }
};
