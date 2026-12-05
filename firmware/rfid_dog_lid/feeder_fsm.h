#pragma once
#include <stdint.h>
#include "config.h"

struct FsmInputs {
  uint32_t now_ms;
  bool valid_tag;
  bool authorized_tag;
  bool ir_blocked;
  bool btn_short;
  bool btn_learn;
};

enum class FeederState : uint8_t {
  CLOSED = 0,
  OPENING,
  OPEN,
  CLOSING,
  LEARN_WAIT
};

struct FsmOutputs {
  FeederState state;
  uint16_t servo_us;
  bool servo_active;
  bool save_scanned_tag;
};

// Pure finite state machine controlling lid motion, grace timer, anti-pinch
// reversal, and tag-learning mode. Contains no hardware or Arduino calls so
// it can be tested directly on a host machine.
class FeederFsm {
 public:
  explicit FeederFsm(uint16_t closed_us = DEFAULT_SERVO_CLOSED_US,
                     uint16_t open_us = DEFAULT_SERVO_OPEN_US)
      : closed_us_(closed_us), open_us_(open_us) {}

  void setCalibration(uint16_t closed_us, uint16_t open_us) {
    closed_us_ = closed_us;
    open_us_ = open_us;
  }

  void forceClosed(uint32_t now_ms) {
    state_ = FeederState::CLOSED;
    progress_ = 0.0f;
    state_entered_ms_ = now_ms;
    last_tick_ms_ = now_ms;
    settle_until_ms_ = now_ms + SERVO_SETTLE_MS;
  }

  FsmOutputs step(const FsmInputs& in) {
    if (!initialized_) {
      initialized_ = true;
      last_tick_ms_ = in.now_ms;
      state_entered_ms_ = in.now_ms;
    }

    uint32_t dt_ms = in.now_ms - last_tick_ms_;
    last_tick_ms_ = in.now_ms;

    bool save_tag = false;

    switch (state_) {
      case FeederState::CLOSED:
        progress_ = 0.0f;
        if (in.btn_learn) {
          enter(FeederState::LEARN_WAIT, in.now_ms);
        } else if (in.authorized_tag || in.btn_short) {
          enter(FeederState::OPENING, in.now_ms);
        }
        break;

      case FeederState::LEARN_WAIT:
        progress_ = 0.0f;
        if (in.valid_tag) {
          save_tag = true;
          enter(FeederState::OPENING, in.now_ms);
        } else if (in.btn_short || (in.now_ms - state_entered_ms_) >= LEARN_TIMEOUT_MS) {
          enter(FeederState::CLOSED, in.now_ms);
        }
        break;

      case FeederState::OPENING: {
        progress_ += static_cast<float>(dt_ms) / static_cast<float>(OPEN_DURATION_MS);
        if (progress_ >= 1.0f) {
          progress_ = 1.0f;
          last_rfid_open_ms_ = in.now_ms;
          last_keep_open_ms_ = in.now_ms;
          settle_until_ms_ = in.now_ms + SERVO_SETTLE_MS;
          enter(FeederState::OPEN, in.now_ms);
        } else if (in.btn_short) {
          enter(FeederState::CLOSING, in.now_ms);
        }
        break;
      }

      case FeederState::OPEN:
        progress_ = 1.0f;
        if (in.authorized_tag) {
          last_rfid_open_ms_ = in.now_ms;
          last_keep_open_ms_ = in.now_ms;
        } else if (in.ir_blocked && (in.now_ms - last_rfid_open_ms_) < MAX_IR_HOLD_MS) {
          last_keep_open_ms_ = in.now_ms;
        }

        if (in.btn_short || (in.now_ms - last_keep_open_ms_) >= GRACE_OPEN_MS) {
          enter(FeederState::CLOSING, in.now_ms);
        }
        break;

      case FeederState::CLOSING: {
        // Anti-pinch safety: reverse immediately if dog returns or IR beam breaks
        if (in.authorized_tag || in.ir_blocked || in.btn_short) {
          enter(FeederState::OPENING, in.now_ms);
          break;
        }
        progress_ -= static_cast<float>(dt_ms) / static_cast<float>(CLOSE_DURATION_MS);
        if (progress_ <= 0.0f) {
          progress_ = 0.0f;
          settle_until_ms_ = in.now_ms + SERVO_SETTLE_MS;
          enter(FeederState::CLOSED, in.now_ms);
        }
        break;
      }
    }

    const bool moving = (state_ == FeederState::OPENING || state_ == FeederState::CLOSING);
    const bool settling = (static_cast<int32_t>(settle_until_ms_ - in.now_ms) > 0);

    FsmOutputs out{};
    out.state = state_;
    out.servo_us = interpolateSmooth(progress_);
    out.servo_active = moving || settling;
    out.save_scanned_tag = save_tag;
    return out;
  }

  FeederState state() const { return state_; }

 private:
  FeederState state_ = FeederState::CLOSED;
  uint16_t closed_us_;
  uint16_t open_us_;
  float progress_ = 0.0f;  // 0.0 = closed, 1.0 = open
  uint32_t state_entered_ms_ = 0;
  uint32_t last_tick_ms_ = 0;
  uint32_t last_rfid_open_ms_ = 0;
  uint32_t last_keep_open_ms_ = 0;
  uint32_t settle_until_ms_ = 0;
  bool initialized_ = false;

  void enter(FeederState next, uint32_t now_ms) {
    state_ = next;
    state_entered_ms_ = now_ms;
  }

  // Smoothstep easing (3t^2 - 2t^3): starts and stops gently with zero trig overhead.
  uint16_t interpolateSmooth(float t) const {
    if (t <= 0.0f) return closed_us_;
    if (t >= 1.0f) return open_us_;
    float eased = t * t * (3.0f - 2.0f * t);
    float span = static_cast<float>(static_cast<int32_t>(open_us_) -
                                    static_cast<int32_t>(closed_us_));
    return static_cast<uint16_t>(static_cast<float>(closed_us_) + eased * span + 0.5f);
  }
};
