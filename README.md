# Siegenia Home Assistant Integration

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/custom-components/hacs)
[![GitHub release](https://img.shields.io/github/release/Mystics27/hass-siegenia)](https://github.com/Mystics27/hass-siegenia/releases)

Home Assistant Custom Integration für **Siegenia** Lüftungsgeräte (AEROPAC, AEROTUBE,
AEROPLUS, AEROVITAL, AEROMAT VT, …) – Steuerung über die native WebSocket-Schnittstelle
der Geräte, ohne Cloud und ohne Umwege über die Siegenia-App.

## 🎯 Unterstützte Geräte

| Typ | Nr. | Unterstützt | Besonderheiten |
|-----|-----|-------------|----------------|
| AEROPAC | 1 | ✅ | Stufen 0–7 |
| AEROMAT VT | 2 | ✅ | Leistung in % |
| DRIVE axxent Family | 3 | ⚠️ | nur Status |
| SENSOAIR | 4 | ⚠️ | nur Status |
| AEROVITAL ambience | 5 | ✅ | Leistung %, Betriebsart |
| MHS Family | 6 | ⚠️ | nur Status |
| ACS | 7 | ⚠️ | nur Status |
| AEROTUBE | 8 | ✅ | Leistung %, Betriebsart IN/OUT/IN_OUT/AUTO |
| GENIUS B | 9 | ⚠️ | veraltet → Universal Module |
| Universal Module | 10 | ⚠️ | nur Status |
| enOcean Converter | 11 | ⚠️ | nur Status |
| VT Upgrade | 12 | ✅ | Leistung %, Betriebsart |
| DRIVE CL | 13 | ⚠️ | nur Status |
| AEROPLUS | 14 | ✅ | Leistung %, Betriebsart inkl. Wärmerückgewinnung |

Die Unterstützung wird **automatisch** anhand des Gerätetyps (`getDevice` → `type`)
erkannt – es muss nichts eingestellt werden.

## ✨ Features

### 🌀 Lüftersteuerung
- **Fan-Entity**: Ein/Aus, Geschwindigkeit in %, Preset-Modi
- **Number-Entity**: direkte Stufeneinstellung (AEROPAC: 0–7) bzw. Leistung in % (AEROTUBE/AEROPLUS)
- **Select-Entity**: Betriebsart
  - `IN` – nur Zuluft (Sommerbetrieb)
  - `OUT` – nur Abluft
  - `IN_OUT` – Zu- und Abluft
  - `IN_OUT_WRG` – Zu- und Abluft mit **Wärmerückgewinnung**
  - `AUTO` – Automatik (nur AEROPLUS)
- **Switch-Entities**: Automatikmodus, Nachtkühlung

### 📊 Sensoren
- Temperatur innen / außen
- Luftfeuchtigkeit innen / außen
- CO₂, VOC, Luftqualität
- Maximaler Luftstrom (m³/h)
- Timer-Restlaufzeit

### 🔧 Services
- `siegenia.set_fan_level` (0–7)
- `siegenia.set_fan_power` (0–100 %)
- `siegenia.set_fan_mode` (IN/OUT/IN_OUT/IN_OUT_WRG/AUTO)
- `siegenia.set_automode`
- `siegenia.set_night_cooling`

## 📦 Installation

### HACS (empfohlen)
1. HACS installieren
2. HACS → Integrationen → ⋮ → Custom repositories
3. `https://github.com/Mystics27/hass-siegenia` hinzufügen, Kategorie: *Integration*
4. „Siegenia" installieren
5. Home Assistant neu starten

### Manuell
Release herunterladen und nach `custom_components/siegenia/` entpacken, HA neu starten.

## ⚙️ Konfiguration

Einstellungen → Geräte & Services → Integration hinzufügen → „Siegenia"

| Feld | Beschreibung | Standard |
|------|--------------|----------|
| IP-Adresse | IP des Geräts | – |
| Port | WebSocket-Port | 443 |
| Benutzername | Login | admin |
| Passwort | Login | 0000 |
| SSL verwenden | WSS aktivieren | ✅ |

## 🎮 Entities

| Platform | Entity | Bedeutung |
|----------|--------|-----------|
| `fan` | Lüfter | Ein/Aus, %, Preset |
| `number` | Lüfterstufe / Lüfterleistung | 0–7 bzw. 0–100 % |
| `select` | Betriebsart | IN / OUT / IN_OUT / IN_OUT_WRG / AUTO |
| `switch` | Automatikmodus | on/off |
| `switch` | Nachtkühlung | on/off |
| `sensor` | Temperatur innen/außen | °C |
| `sensor` | Luftfeuchtigkeit innen/außen | % |
| `sensor` | CO₂ / VOC / Luftqualität | – |
| `sensor` | Maximaler Luftstrom | m³/h |
| `sensor` | Timer Restlaufzeit | – |
| `binary_sensor` | Gerät aktiv | on/off |

### Beispiel: Wärmerückgewinnung im Winter, nur Zuluft im Sommer
```yaml
automation:
  - alias: "Lüftung WRG im Winter / Zuluft im Sommer"
    trigger:
      - platform: template
        value_template: "{{ states('sensor.aeroplus_temperature_outdoor') | float(0) < 15 }}"
    action:
      - choose:
          - conditions:
              - condition: template
                value_template: "{{ states('sensor.aeroplus_temperature_outdoor') | float(0) < 15 }}"
            sequence:
              - service: select.select_option
                target: { entity_id: select.aeroplus_fan_mode }
                data: { option: "IN_OUT_WRG" }
        default:
          - service: select.select_option
            target: { entity_id: select.aeroplus_fan_mode }
            data: { option: "IN" }
```

## 🐛 Troubleshooting

**„Device registry field model must be a string, got int"**
Diese Meldung ist mit Version 2.0.0 behoben. Update einspielen, Integration neu laden
(ggf. Gerät in der Geräteübersicht einmal löschen und neu anlegen).

**„Failed to login to device"**
Benutzername/Passwort prüfen (`admin`/`0000`, `user`/`0000`, WLAN-Passwort), Port 443
(default) bzw. 80/8080 testen, SSL testweise deaktivieren.

**Keine Sensoren?**
Gerätetyp wird aus `getDevice` gelesen. Bitte Debug-Log posten
(`custom_components.siegenia: debug`) – das Gerät muss mit `getDeviceState`/`getDeviceParams`
Daten liefern.

## 📝 Changelog

### v2.0.0
- 🐛 **Fix:** Device Registry akzeptiert wieder Integer-Modelle (HA 2026.12)
- ✨ AEROTUBE / AEROPLUS / AEROVITAL Unterstützung (Leistung %, Betriebsart)
- ✨ Select-Entity für Betriebsart (inkl. `IN_OUT_WRG` = Wärmerückgewinnung)
- ✨ Switch-Entities für Automatikmodus und Nachtkühlung
- ✨ Sensoren für Temperatur/Feuchte/CO₂/VOC/Luftstrom
- ✨ Live-Push-Nachrichten des Geräts werden jetzt verarbeitet
- ✨ Services für Leistung, Betriebsart, Automatikmodus, Nachtkühlung
- ✨ Neuer Service-Resolver (Entities werden dem richtigen Gerät zugeordnet)
- 📚 Neue README

## 💡 Beitragen
Fork → Branch → Commit → Pull Request. Issue bitte mit HA-Version, Gerätemodell und Debug-Log
melden.

## 🏆 Credits
- [ioBroker Siegenia Adapter](https://github.com/Apollon77/ioBroker.siegenia) von Apollon77
  (Mapping der Gerätetypen, Felder und Betriebsarten)