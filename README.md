# Pi Arduino Bridge

A simple bridge for Raspberry Pi and Arduino serial communication with practical examples.

## Overview

This project demonstrates bidirectional serial communication between a Raspberry Pi and an Arduino board. It's designed for beginners who want to integrate both platforms in their hardware projects.

## Features

- Bidirectional serial communication
- JSON message protocol
- Error handling and reconnection
- Ready-to-use examples
- Wiring diagrams included

## Hardware Requirements

- Raspberry Pi (any model with GPIO pins)
- Arduino (Uno, Nano, or compatible)
- USB cable or jumper wires
- Optional: LEDs, sensors for testing

## Quick Start

### 1. Wire the Hardware

Connect Pi UART to Arduino:
```
Pi GPIO 14 (TX)  → Arduino RX (Pin 0)
Pi GPIO 15 (RX)  → Arduino TX (Pin 1)
Pi GND           → Arduino GND
```

See [docs/WIRING.md](docs/WIRING.md) for detailed diagrams.

### 2. Upload Arduino Code

Open `arduino/arduino_bridge.ino` in Arduino IDE and upload to your board.

### 3. Run Python Script on Pi

```bash
cd raspberrypi
pip install -r requirements.txt
python pi_bridge.py
```

## Project Structure

```
pi-arduino-bridge/
├── arduino/
│   └── arduino_bridge.ino    # Arduino sketch
├── raspberrypi/
│   ├── pi_bridge.py          # Main Python script
│   └── requirements.txt      # Python dependencies
├── docs/
│   ├── HARDWARE.md           # Hardware setup guide
│   └── WIRING.md             # Wiring diagrams
├── README.md
└── LICENSE
```

## Communication Protocol

Messages are exchanged in JSON format:

```json
{"type": "command", "action": "led_on", "pin": 13}
{"type": "response", "status": "ok", "data": {"pin": 13, "state": "high"}}
{"type": "sensor", "name": "temperature", "value": 23.5}
```

## Supported Commands

| Command | Description | Example |
|---------|-------------|---------|
| `led_on` | Turn LED on | `{"type":"command","action":"led_on","pin":13}` |
| `led_off` | Turn LED off | `{"type":"command","action":"led_off","pin":13}` |
| `read_analog` | Read analog pin | `{"type":"command","action":"read_analog","pin":A0}` |
| `read_digital` | Read digital pin | `{"type":"command","action":"read_digital","pin":7}` |
| `set_pwm` | Set PWM output | `{"type":"command","action":"set_pwm","pin":9,"value":128}` |

## Troubleshooting

### Permission Denied on Serial Port

```bash
sudo usermod -a -G dialout $USER
# Logout and login again
```

### UART Not Available on Pi

Enable UART in Raspberry Pi configuration:
```bash
sudo raspi-config
# Interface Options → Serial → Disable login shell, Enable hardware
```

## Contributing

Contributions are welcome! Please open an issue or submit a pull request.

## License

MIT License - See [LICENSE](LICENSE) for details.

## Author

Created by [xiaowen-shang](https://github.com/xiaowen-shang)
