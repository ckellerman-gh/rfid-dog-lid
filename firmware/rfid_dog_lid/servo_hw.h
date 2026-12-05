#pragma once
#include <stdint.h>
#include "config.h"

#ifdef __AVR__
#include <Arduino.h>
#include <avr/io.h>
#endif

// Hardware Timer1 Fast PWM servo driver on Pin D9 (OC1A).
//
// Why not Arduino's built-in Servo.h?
// SoftwareSerial disables CPU interrupts for ~1 ms per incoming RFID byte
// (at 9600 baud). Because Servo.h relies on timer interrupts to toggle its pin,
// incoming RFID frames cause severe servo jitter/twitching.
// Using Timer1 Fast PWM (Mode 14, prescaler /8, TOP = 39999 -> exact 50 Hz,
// 0.5 us resolution) generates pulses purely in silicon with zero interrupts.
class ServoHw {
 public:
  void begin(uint16_t initial_us) {
    pulse_us_ = clampUs(initial_us);
#ifdef __AVR__
    pinMode(PIN_SERVO, OUTPUT);
    digitalWrite(PIN_SERVO, LOW);

    // Stop Timer1 before configuring
    TCCR1A = 0;
    TCCR1B = 0;
    TCNT1 = 0;

    // 16 MHz / 8 = 2 MHz -> 0.5 us per tick; 40000 ticks = 20.000 ms (50 Hz)
    ICR1 = 39999;
    OCR1A = pulse_us_ * 2U;

    // Fast PWM mode 14 (WGM13:0 = 1110), prescaler /8 (CS11)
    TCCR1A = _BV(WGM11);
    TCCR1B = _BV(WGM13) | _BV(WGM12) | _BV(CS11);
#endif
  }

  void attach() {
    attached_ = true;
#ifdef __AVR__
    OCR1A = pulse_us_ * 2U;
    TCCR1A |= _BV(COM1A1);  // Connect OC1A (D9) to hardware PWM
#endif
  }

  void detach() {
    attached_ = false;
#ifdef __AVR__
    TCCR1A &= static_cast<uint8_t>(~_BV(COM1A1));
    digitalWrite(PIN_SERVO, LOW);
#endif
  }

  void writeMicroseconds(uint16_t us) {
    pulse_us_ = clampUs(us);
#ifdef __AVR__
    OCR1A = pulse_us_ * 2U;
#endif
  }

  uint16_t readMicroseconds() const { return pulse_us_; }
  bool isAttached() const { return attached_; }

 private:
  uint16_t pulse_us_ = DEFAULT_SERVO_CLOSED_US;
  bool attached_ = false;

  static uint16_t clampUs(uint16_t us) {
    if (us < SERVO_MIN_US) return SERVO_MIN_US;
    if (us > SERVO_MAX_US) return SERVO_MAX_US;
    return us;
  }
};
