# Ulises Node

Firmware for the Ulises weather station: an ESP32 that measures temperature and humidity with a DHT22 sensor and sends each reading over Wi-Fi to the Ulises Weather Report System. It is written in MicroPython.

The server that stores the readings and draws the charts lives in a separate repository, [ulises-api](https://github.com/eguarda-97/ulises-api).

## How it works

Every time the board wakes up, it runs one full cycle:

1. Connects to Wi-Fi.
2. Synchronizes its clock over NTP, with up to three attempts.
3. Reads temperature and humidity from the DHT22.
4. Sends the reading to the API.
5. Goes into deep sleep for 620 seconds (10 minutes and 20 seconds) to save power.

Waking from deep sleep restarts the board, so the cycle begins again from `main.py`. If an unexpected error reaches `main.py`, the board resets and tries again.

## Hardware

| Part | Connection |
|---|---|
| ESP32 with MicroPython firmware | |
| DHT22 data pin | GPIO 15 |
| Status LED | GPIO 2, on while the board is awake |

## Setup

1. Flash the MicroPython firmware onto the ESP32.
2. Copy `config.example.py` to `config.py` and fill in your values:

   | Variable | Description |
   |---|---|
   | `wifi_ssid` | Wi-Fi network name |
   | `wifi_pass` | Wi-Fi password |
   | `post_url` | Full URL of the API endpoint that saves readings |
   | `api_key` | API key generated on the server |

3. Upload `main.py`, `device.py` and `config.py` to the board. [Thonny](https://thonny.org) works well for this.
4. Reset the board. The first reading should reach the server once it connects to Wi-Fi.

`config.py` holds credentials and is ignored by git. Do not commit it.

## API request

Each reading is a `POST` request with a JSON body, where `t` is the temperature in °C and `h` is the relative humidity in %:

```http
POST /temp_hum/save/
Authorization: API-Key <api_key>
Content-Type: application/json

{"t": 21.4, "h": 48.2}
```

## Project structure

| File | Purpose |
|---|---|
| `main.py` | Entry point: runs the cycle and resets the board on errors |
| `device.py` | `Device` class with Wi-Fi, clock, sensor, upload and sleep logic |
| `config.example.py` | Template for `config.py` |

## Known limitations

- The Wi-Fi connection has no timeout, so the board stays awake until the network is available.
- If the sensor read fails, the cycle still sends a reading with both values set to 0.
- Readings are not stored on the board. If a request fails, that reading is lost.

## To do

- Over-the-air (OTA) deploys and configuration.
