#pragma once
#include <stdint.h>
#include "fdx_b_parser.h"  // Shares RfidTag struct

// Streaming parser for RDM6300 125 kHz EM4100 UART frames (9600 8N1).
// Frame layout (14 bytes total):
//   [0]      0x02 (STX)
//   [1..10]  10 ASCII hex chars: 40-bit tag data (MSB first: 2 version + 8 UID)
//   [11..12] 2 ASCII hex chars: XOR checksum of the 5 decoded data bytes
//   [13]     0x03 (ETX)
class Rdm6300Parser {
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

    pos_ = 0;
    return decode(out);
  }

  void reset() { pos_ = 0; }

 private:
  static constexpr uint8_t kFrameLen = 14;
  uint8_t buf_[kFrameLen] = {};
  uint8_t pos_ = 0;

  static int8_t hexVal(uint8_t c) {
    if (c >= '0' && c <= '9') return static_cast<int8_t>(c - '0');
    if (c >= 'A' && c <= 'F') return static_cast<int8_t>(c - 'A' + 10);
    if (c >= 'a' && c <= 'f') return static_cast<int8_t>(c - 'a' + 10);
    return -1;
  }

  static bool parseHexByte(uint8_t hi, uint8_t lo, uint8_t& out) {
    int8_t h = hexVal(hi);
    int8_t l = hexVal(lo);
    if (h < 0 || l < 0) return false;
    out = static_cast<uint8_t>((h << 4) | l);
    return true;
  }

  bool decode(RfidTag& out) const {
    if (buf_[0] != 0x02 || buf_[13] != 0x03) {
      return false;
    }

    uint64_t id_val = 0;
    uint8_t xsum = 0;
    for (uint8_t i = 0; i < 5; ++i) {
      uint8_t b = 0;
      if (!parseHexByte(buf_[1 + i * 2], buf_[2 + i * 2], b)) {
        return false;
      }
      xsum ^= b;
      id_val = (id_val << 8) | b;
    }

    uint8_t rx_sum = 0;
    if (!parseHexByte(buf_[11], buf_[12], rx_sum) || rx_sum != xsum) {
      return false;
    }

    out.country = 0;  // 125 kHz EM4100 tags have no ISO country code
    out.id = id_val;
    out.animal = true;
    return true;
  }
};
