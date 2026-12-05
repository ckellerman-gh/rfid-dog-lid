#pragma once
#include <stdint.h>

struct RfidTag {
  uint16_t country;
  uint64_t id;
  bool animal;
};

// Streaming parser for WL-134 / WL-134A 30-byte ASCII FDX-B UART frames (9600 8N2).
// Frame layout:
//   [0]      0x02 (STX)
//   [1..10]  10 ASCII hex chars: Tag ID (LSB nibble first)
//   [11..14] 4 ASCII hex chars: Country code (LSB nibble first)
//   [15]     Data flag ('0'/'1')
//   [16]     Animal flag ('0'/'1')
//   [17..26] Reserved ASCII chars
//   [27]     XOR checksum of bytes [1..26]
//   [28]     Bitwise NOT (~checksum) of byte [27]
//   [29]     0x03 (ETX)
class FdxBParser {
 public:
  bool feed(uint8_t byte, RfidTag& out) {
    if (byte == 0x02) {
      buf_[0] = byte;
      pos_ = 1;
      return false;
    }
    if (pos_ == 0) {
      return false;  // Wait for STX
    }

    buf_[pos_++] = byte;
    if (pos_ < kFrameLen) {
      return false;
    }

    pos_ = 0;  // Reset for next frame regardless of outcome
    return decode(out);
  }

  void reset() { pos_ = 0; }

 private:
  static constexpr uint8_t kFrameLen = 30;
  uint8_t buf_[kFrameLen] = {};
  uint8_t pos_ = 0;

  static int8_t hexVal(uint8_t c) {
    if (c >= '0' && c <= '9') return static_cast<int8_t>(c - '0');
    if (c >= 'A' && c <= 'F') return static_cast<int8_t>(c - 'A' + 10);
    if (c >= 'a' && c <= 'f') return static_cast<int8_t>(c - 'a' + 10);
    return -1;
  }

  // Decode LSB-first ASCII hex slice [start..end] inclusive into an integer.
  static bool parseLsbHex(const uint8_t* data, uint8_t start, uint8_t end, uint64_t& value) {
    value = 0;
    for (int8_t i = static_cast<int8_t>(end); i >= static_cast<int8_t>(start); --i) {
      int8_t nib = hexVal(data[i]);
      if (nib < 0) return false;
      value = (value << 4) | static_cast<uint64_t>(nib);
    }
    return true;
  }

  bool decode(RfidTag& out) const {
    if (buf_[0] != 0x02 || buf_[29] != 0x03) {
      return false;
    }

    uint8_t xsum = 0;
    for (uint8_t i = 1; i <= 26; ++i) {
      xsum ^= buf_[i];
    }
    if (buf_[27] != xsum || buf_[28] != static_cast<uint8_t>(~xsum)) {
      return false;
    }

    uint64_t id_val = 0;
    uint64_t country_val = 0;
    if (!parseLsbHex(buf_, 1, 10, id_val) || !parseLsbHex(buf_, 11, 14, country_val)) {
      return false;
    }

    out.id = id_val;
    out.country = static_cast<uint16_t>(country_val);
    out.animal = (buf_[16] == '1');
    return true;
  }
};
