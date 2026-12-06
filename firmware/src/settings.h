// Lädt deine config.h. Fehlt sie, nimmt der Build die Vorlage (damit ein frischer Klon baut).
#pragma once
#if __has_include("config.h")
#include "config.h"
#endif
#ifndef WIFI_SSID   // keine eigene config.h (oder eine fremde aus einer Bibliothek)
#warning "config.h fehlt: nutze config.example.h (cp src/config.example.h src/config.h)"
#include "config.example.h"
#endif
