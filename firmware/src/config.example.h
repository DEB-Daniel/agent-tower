// Kopieren nach config.h und anpassen. config.h wird nicht committet.
#pragma once
#define WIFI_SSID      "MeinWLAN"
#define WIFI_PASSWORD  "geheim"
#define BRIDGE_HOST    "192.168.1.50"   // IP des PCs mit der Bridge
#define BRIDGE_PORT    8787
#define BRIDGE_TOKEN   ""               // = AGENT_LIGHT_TOKEN (nur Buchstaben und Ziffern)

// Pins (Standard: ESP32-C3 DevKit / ESP8266 D1 mini)
#if defined(ESP32)
  #define PIN_R 3
  #define PIN_G 4
  #define PIN_B 5
  #define PIN_STRIP 8     // Datenleitung WS2812 (Achtung: GPIO8 = Onboard-LED bei manchen C3-Boards)
  #define PIN_BUTTON 9    // BOOT-Taste, kann direkt als Taster dienen
  #define PIN_BUZZER 10
#else
  #define PIN_R 12        // D6
  #define PIN_G 13        // D7
  #define PIN_B 14        // D5
  #define PIN_STRIP 4     // D2
  #define PIN_BUTTON 0    // D3 / FLASH-Taste
  #define PIN_BUZZER 5    // D1
#endif
#define RGB_COMMON_ANODE 0  // 1 bei gemeinsamer Anode (+), 0 bei gemeinsamer Kathode (GND)
#define USE_BUZZER 0
