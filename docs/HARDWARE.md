# Hardware Setup Guide

This guide covers the hardware requirements and setup for the Pi-Arduino Bridge project.

## Components Needed

### Required
- **Raspberry Pi** (Any model with GPIO)
  - Pi 5, 4, 3, Zero W, or Pico W
  - Power supply
  - microSD card with Raspberry Pi OS

- **Arduino Board**
  - Arduino Uno R3 (recommended for beginners)
  - Arduino Nano
  - Arduino Leonardo
  - Or any compatible clone

- **Connection Method** (choose one)
  - USB cable (Type-A to Type-B for Uno, or Type-A to Micro-USB for Nano)
  - Jumper wires for UART connection

### Optional but Recommended
- **LEDs** - 2x (one for testing, one as status indicator)
- **Resistors** - 220Ω or 330Ω for LEDs
- **Breadboard** - for prototyping
- **Multimeter** - for debugging

## Connection Methods

### Method 1: USB Connection (Recommended for Beginners)

**Advantages:**
- Simple plug-and-play
- No additional wiring needed
- Arduino is powered by Pi's USB port

**Setup:**
1. Connect Arduino to Raspberry Pi via USB cable
2. Arduino will appear as `/dev/ttyUSB0` or `/dev/ttyACM0`

### Method 2: UART/GPIO Connection (For Advanced Users)

**Advantages:**
- Frees up USB ports
- Lower latency
- Better for permanent installations

**Wiring Diagram:**

```
Raspberry Pi          Arduino
============          =======
GPIO 14 (TX)  ----->  RX (Pin 0)
GPIO 15 (RX)  <-----  TX (Pin 1)
GND           ------  GND
```

**⚠️ Important:**
- Arduino Uno/Nano operate at 5V logic
- Raspberry Pi GPIO is 3.3V only
- **Direct connection may damage your Pi!**

**Use a Logic Level Converter:**
```
Pi 3.3V side          5V side (Arduino)
============          ================
3.3V          <---->  3.3V (or LV)
GPIO 14 (TX)  <---->  TX (LV side)
GPIO 15 (RX)  <---->  RX (LV side)
GND           <---->  GND

5V            <---->  5V (HV side)
TX (HV side)  ----->  Arduino RX
RX (HV side)  <-----  Arduino TX
GND           <---->  GND
```

## Power Considerations

### USB Power Budget
- Raspberry Pi 4: Can power Arduino directly via USB
- Raspberry Pi Zero: May struggle with power-hungry Arduino clones
- Consider powered USB hub if experiencing issues

### External Power
For reliable operation with multiple sensors:
1. Power Arduino externally (7-12V via Vin or 5V via USB)
2. Connect only GND, TX, and RX between Pi and Arduino
3. Ensure common ground connection

## Pin Reference

### Arduino Uno Pinout
```
                    +-----+
       +------------| USB |------------+
       |            +-----+            |
  BROWN| [ ]D13/SCK        MISO/D12[ ] |
       | [ ]3.3V           MOSI/D11[ ]~|
       | [ ]V.ref     ___    SS/D10[ ]~|
       | [ ]A0       / N \       D9[ ]~|
       | [ ]A1      /  A  \      D8[ ] |
       | [ ]A2      \  N  /      D7[ ] |
       | [ ]A3       \_0_/       D6[ ]~|
       | [ ]A4/SDA               D5[ ]~|
       | [ ]A5/SCL               D4[ ] |
       | [ ]A6              INT1/D3[ ]~|
       | [ ]A7              INT0/D2[ ] |
       | [ ]5V                  GND[ ] |
       | [ ]RST                 RST[ ] |
       | [ ]GND   5V MOSI GND   TX1[ ] |
       | [ ]Vin   [ ] [ ] [ ]   RX0[ ] |
       |          [ ] [ ] [ ]          |
       |          MISO SCK RST         |
       | NANO-V3                       |
       +-------------------------------+
```

### Raspberry Pi 40-Pin Header
```
       3.3V  (1) (2)  5V    
   SDA/GPIO2  (3) (4)  5V    
   SCL/GPIO3  (5) (6)  GND   
       GPIO4  (7) (8)  GPIO14 (TXD)
         GND  (9) (10) GPIO15 (RXD)
      GPIO17 (11) (12) GPIO18 
      GPIO27 (13) (14) GND   
      GPIO22 (15) (16) GPIO23 
       3.3V (17) (18) GPIO24 
      GPIO10 (19) (20) GND   
       GPIO9 (21) (22) GPIO25 
      GPIO11 (23) (24) GPIO8 
         GND (25) (26) GPIO7 
   ID_SD/GPIO0 (27) (28) GPIO1  ID_SC
       GPIO5 (29) (30) GND   
       GPIO6 (31) (32) GPIO12 
      GPIO13 (33) (34) GND   
      GPIO19 (35) (36) GPIO16 
      GPIO26 (37) (38) GPIO20 
         GND (39) (40) GPIO21 
```

## Enable UART on Raspberry Pi

Before using GPIO UART, enable it:

```bash
# Using raspi-config
sudo raspi-config
# Interface Options -> Serial Port
# Disable login shell over serial
# Enable serial port hardware

# Or manually edit config
sudo nano /boot/firmware/config.txt
# Add: enable_uart=1

# Reboot
sudo reboot
```

Verify UART is available:
```bash
ls -la /dev/serial*
```

Should show:
```
/dev/serial0 -> /dev/ttyAMA0
/dev/serial1 -> /dev/ttyS0
```

## Troubleshooting

### Permission Denied
```bash
# Add user to dialout group
sudo usermod -a -G dialout $USER
# Logout and login again
```

### Port Not Found
```bash
# List available serial ports
ls /dev/tty*

# Check dmesg for connection messages
dmesg | tail -20
```

### Garbage Data
- Check baudrate matches (default: 115200)
- Verify ground connection
- Try shorter wires
- Use twisted pair for TX/RX

## Next Steps

After hardware setup:
1. Upload Arduino sketch
2. Install Python dependencies
3. Run the bridge script
4. Test communication

See [WIRING.md](WIRING.md) for specific project wiring diagrams.
