// LED-Abstraktion: main.cpp kennt nur LedDriver. Welche Hardware, entscheidet ein Build-Flag.
#pragma once
#include <Arduino.h>
#if __has_include("config.h")
#include "config.h"
#else
#include "config.example.h"
#endif

class LedDriver {
 public:
  virtual void begin() = 0;
  virtual int count() const = 0;
  virtual void set(int i, uint8_t r, uint8_t g, uint8_t b) = 0;  // Werte 0–255, linear (keine Gamma-Korrektur)
  virtual void show() = 0;
  virtual ~LedDriver() {}
};

// Eine RGB-LED an drei PWM-Pins (je 220 Ω Vorwiderstand)
class RgbPwmDriver : public LedDriver {
  uint8_t c[3] = {0, 0, 0};
 public:
  void begin() override {
    pinMode(PIN_R, OUTPUT); pinMode(PIN_G, OUTPUT); pinMode(PIN_B, OUTPUT);
#if defined(ESP8266)
    analogWriteRange(255);
    analogWriteFreq(1000);
#endif
  }
  int count() const override { return 1; }
  void set(int, uint8_t r, uint8_t g, uint8_t b) override { c[0] = r; c[1] = g; c[2] = b; }
  void show() override {
    const uint8_t pins[3] = {PIN_R, PIN_G, PIN_B};
    for (int k = 0; k < 3; k++) analogWrite(pins[k], RGB_COMMON_ANODE ? 255 - c[k] : c[k]);
  }
};

#ifdef LED_STRIP
#include <Adafruit_NeoPixel.h>
#ifndef LED_COUNT
#define LED_COUNT 8
#endif
// WS2812/NeoPixel-Streifen oder -Ring
class StripDriver : public LedDriver {
  Adafruit_NeoPixel px{LED_COUNT, PIN_STRIP, NEO_GRB + NEO_KHZ800};
 public:
  void begin() override { px.begin(); px.clear(); px.show(); }
  int count() const override { return LED_COUNT; }
  void set(int i, uint8_t r, uint8_t g, uint8_t b) override { px.setPixelColor(i, r, g, b); }
  void show() override { px.show(); }
};
#endif
