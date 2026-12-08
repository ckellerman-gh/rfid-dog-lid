#include <cassert>
#include <cstdio>
#include <cstring>
#include "fdx_b_parser.h"
#include "rdm6300_parser.h"
#include "feeder_fsm.h"
#include "tag_store.h"

namespace {

// Build a valid 30-byte WL-134 ASCII frame with LSB-first hex encoding.
void buildFrame(uint16_t country, uint64_t id, bool animal, uint8_t out[30]) {
  static constexpr char kHex[] = "0123456789ABCDEF";
  std::memset(out, '0', 30);
  out[0] = 0x02;
  out[29] = 0x03;

  uint64_t v = id;
  for (int i = 1; i <= 10; ++i) {
    out[i] = static_cast<uint8_t>(kHex[v & 0x0F]);
    v >>= 4;
  }

  uint16_t c = country;
  for (int i = 11; i <= 14; ++i) {
    out[i] = static_cast<uint8_t>(kHex[c & 0x0F]);
    c >>= 4;
  }

  out[15] = '0';
  out[16] = animal ? '1' : '0';

  uint8_t xsum = 0;
  for (int i = 1; i <= 26; ++i) {
    xsum ^= out[i];
  }
  out[27] = xsum;
  out[28] = static_cast<uint8_t>(~xsum);
}

template <typename Parser>
bool feedFrame(Parser& p, const uint8_t* bytes, size_t n, RfidTag& tag) {
  bool got = false;
  for (size_t i = 0; i < n; ++i) {
    if (p.feed(bytes[i], tag)) got = true;
  }
  return got;
}

void testFdxBParser() {
  FdxBParser parser;
  uint8_t frame[30];
  RfidTag tag{};

  // Valid frame: country 900 (0x0384 -> LSB hex "4830"), 38-bit microchip ID
  const uint64_t kDogId = 0x000A1B2C3DULL;
  buildFrame(900, kDogId, true, frame);
  assert(frame[11] == '4' && frame[12] == '8' && frame[13] == '3' && frame[14] == '0');
  assert(feedFrame(parser, frame, 30, tag));
  assert(tag.country == 900);
  assert(tag.id == kDogId);
  assert(tag.animal == true);

  // Leading garbage bytes followed by valid frame must recover cleanly
  const uint8_t garbage[] = {0xFF, 0x11, 0x03, 'A', 'B'};
  assert(!feedFrame(parser, garbage, sizeof(garbage), tag));
  assert(feedFrame(parser, frame, 30, tag));
  assert(tag.country == 900 && tag.id == kDogId);

  // Bad XOR checksum rejected
  uint8_t badXor[30];
  std::memcpy(badXor, frame, 30);
  badXor[27] ^= 0x01;
  assert(!feedFrame(parser, badXor, 30, tag));

  // Bad inverted checksum rejected
  uint8_t badInv[30];
  std::memcpy(badInv, frame, 30);
  badInv[28] ^= 0x01;
  assert(!feedFrame(parser, badInv, 30, tag));

  // Missing ETX rejected
  uint8_t badEtx[30];
  std::memcpy(badEtx, frame, 30);
  badEtx[29] = 'X';
  assert(!feedFrame(parser, badEtx, 30, tag));

  // Non-hex character inside ID field rejected
  uint8_t badHex[30];
  std::memcpy(badHex, frame, 30);
  badHex[3] = 'Z';
  uint8_t x = 0;
  for (int i = 1; i <= 26; ++i) x ^= badHex[i];
  badHex[27] = x;
  badHex[28] = static_cast<uint8_t>(~x);
  assert(!feedFrame(parser, badHex, 30, tag));
}

void testRdm6300Parser() {
  Rdm6300Parser parser;
  RfidTag tag{};

  // Valid 14-byte RDM6300 frame: payload "62E3086CED", XOR = 0x62^0xE3^0x08^0x6C^0xED = 0x08
  const uint8_t valid[] = {
      0x02, '6', '2', 'E', '3', '0', '8', '6', 'C', 'E', 'D', '0', '8', 0x03};
  assert(feedFrame(parser, valid, sizeof(valid), tag));
  assert(tag.country == 0);
  assert(tag.id == 0x62E3086CEDULL);
  assert(tag.animal == true);

  // Recover cleanly after leading garbage bytes
  const uint8_t garbage[] = {0xAA, 0x03, 'Z'};
  assert(!feedFrame(parser, garbage, sizeof(garbage), tag));
  assert(feedFrame(parser, valid, sizeof(valid), tag));
  assert(tag.id == 0x62E3086CEDULL);

  // Bad XOR checksum rejected
  uint8_t badXor[14];
  std::memcpy(badXor, valid, 14);
  badXor[12] = '9';
  assert(!feedFrame(parser, badXor, 14, tag));

  // Missing ETX rejected
  uint8_t badEtx[14];
  std::memcpy(badEtx, valid, 14);
  badEtx[13] = 0x00;
  assert(!feedFrame(parser, badEtx, 14, tag));

  // Non-hex character rejected
  uint8_t badHex[14];
  std::memcpy(badHex, valid, 14);
  badHex[4] = 'G';
  assert(!feedFrame(parser, badHex, 14, tag));
}

void testTagStore() {
  TagStore store;
  assert(store.data().count == 0);
  assert(!store.isAuthorized(900, 12345));

  // Add up to MAX_SAVED_TAGS (4), verify dedup and full rejection
  assert(store.addTag(900, 1001));
  assert(store.addTag(900, 1001));  // Duplicate ignored, count stays 1
  assert(store.data().count == 1);
  assert(store.addTag(900, 1002));
  assert(store.addTag(840, 2001));
  assert(store.addTag(985, 3001));
  assert(!store.addTag(900, 9999));  // 5th distinct tag rejected
  assert(store.isAuthorized(840, 2001));

  // CRC serialization round-trip & corruption detection
  StoreData raw = store.snapshotForSave();
  TagStore loaded;
  assert(loaded.loadFromBytes(raw));
  assert(loaded.isAuthorized(985, 3001));

  raw.tags[0].id ^= 1;  // Corrupt payload
  assert(!loaded.loadFromBytes(raw));

  store.clearTags();
  assert(store.data().count == 0);
  assert(!store.isAuthorized(900, 1001));
}

void testFeederFsm() {
  FeederFsm fsm(850, 2150);

  // Unknown tag keeps lid closed
  FsmOutputs out = fsm.step({0, true, false, false, false, false});
  assert(out.state == FeederState::CLOSED);
  assert(out.servo_us == 850);
  assert(!out.servo_active);

  // Authorized tag triggers smooth opening
  out = fsm.step({100, true, true, false, false, false});
  assert(out.state == FeederState::OPENING);
  assert(out.servo_active);

  // Midpoint of OPEN_DURATION_MS (900 ms) -> smoothstep(0.5) = 0.5 -> 1500 us
  out = fsm.step({100 + OPEN_DURATION_MS / 2, false, false, false, false, false});
  assert(out.state == FeederState::OPENING);
  assert(out.servo_us == 1500);

  // Complete opening
  out = fsm.step({100 + OPEN_DURATION_MS, false, false, false, false, false});
  assert(out.state == FeederState::OPEN);
  assert(out.servo_us == 2150);
  assert(out.servo_active);  // Settling

  // After settle time, servo detaches to stay silent and cool
  out = fsm.step({100 + OPEN_DURATION_MS + SERVO_SETTLE_MS + 1, false, false, false, false, false});
  assert(out.state == FeederState::OPEN);
  assert(!out.servo_active);

  // Grace timer expires -> CLOSING
  uint32_t closeStart = 100 + OPEN_DURATION_MS + GRACE_OPEN_MS;
  out = fsm.step({closeStart, false, false, false, false, false});
  assert(out.state == FeederState::CLOSING);
  assert(out.servo_active);

  // Advance halfway into close, then trigger IR anti-pinch obstacle -> reverses!
  out = fsm.step({closeStart + CLOSE_DURATION_MS / 2, false, false, false, false, false});
  assert(out.state == FeederState::CLOSING);
  assert(out.servo_us == 1500);

  out = fsm.step({closeStart + CLOSE_DURATION_MS / 2 + 10, false, false, true, false, false});
  assert(out.state == FeederState::OPENING);

  // Re-open completely, close cleanly via manual button
  out = fsm.step({closeStart + CLOSE_DURATION_MS / 2 + 10 + OPEN_DURATION_MS, false, false, false, false, false});
  assert(out.state == FeederState::OPEN);
  out = fsm.step({closeStart + 10000, false, false, false, true, false});
  assert(out.state == FeederState::CLOSING);
  out = fsm.step({closeStart + 10000 + CLOSE_DURATION_MS, false, false, false, false, false});
  assert(out.state == FeederState::CLOSED);
  assert(out.servo_us == 850);

  // Learn mode timeout returns to CLOSED; Learn mode + valid tag saves & opens
  out = fsm.step({50000, false, false, false, false, true});
  assert(out.state == FeederState::LEARN_WAIT);
  out = fsm.step({50000 + LEARN_TIMEOUT_MS, false, false, false, false, false});
  assert(out.state == FeederState::CLOSED);

  out = fsm.step({70000, false, false, false, false, true});
  assert(out.state == FeederState::LEARN_WAIT);
  out = fsm.step({70500, true, false, false, false, false});
  assert(out.save_scanned_tag);
  assert(out.state == FeederState::OPENING);
}

}  // namespace

int main() {
  testFdxBParser();
  testRdm6300Parser();
  testTagStore();
  testFeederFsm();
  std::printf("All firmware unit tests passed.\n");
  return 0;
}
