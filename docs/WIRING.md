# Wiring Diagrams

Visual reference for connecting Raspberry Pi and Arduino.

## Simple LED Test Setup

### Components
- 1x LED (any color)
- 1x 220Ω resistor
- Jumper wires

### Arduino Wiring
```
Arduino Pin 13 ---[220Ω]--- LED+ --- LED- --- GND
```

### Full Setup with USB Connection
```
┌─────────────┐                    ┌──────────┐
│ Raspberry Pi│     USB Cable      │ Arduino  │
│             │<------------------->│          │
│  /dev/tty   │                    │  Pin 13  │----[R]---- LED
│   USB0      │                    │   LED    │          |
│             │                    │          │---------- GND
└─────────────┘                    └──────────┘
```

## UART Connection (with Logic Level Converter)

### Recommended Wiring for Pi GPIO to Arduino

```
Raspberry Pi                    Logic Level Converter              Arduino
============                    ====================              =======
3.3V (Pin 1)  ---------------->  LV (Low Voltage)    ---------->  3.3V
GPIO14/TX (8) ---------------->  TX1 (LV)            
                                 TX2 (HV)            ---------->  RX (Pin 0)
GPIO15/RX (10)<----------------  RX1 (LV)
                                 RX2 (HV)  <---------  TX (Pin 1)
GND (Pin 6)   ---------------->  GND (both sides)    ---------->  GND
                                 HV (High Voltage)   ---------->  5V
```

### Without Level Converter (Use at Your Own Risk!)

**⚠️ WARNING: This may damage your Raspberry Pi!**

Only use if:
- Arduino is 3.3V variant (Due, Zero, MKR series)
- Or you're using a voltage divider on TX

```
Raspberry Pi          Arduino (3.3V only!)
============          ====================
GPIO 14 (TX)  ----->  RX
GPIO 15 (RX)  <-----  TX
GND           ------  GND
```

## Sensor Example: Temperature Monitoring

### Components
- 1x TMP36 temperature sensor
- 1x LED with 220Ω resistor
- Jumper wires

### Wiring Diagram
```
Arduino:
--------
5V  -----> TMP36 VCC
A0  <----- TMP36 VOUT
GND -----> TMP36 GND

Pin 13 --->[220Ω]---> LED+ ---> LED- ---> GND

Raspberry Pi:
-------------
USB ------> Arduino USB (for communication)
```

## Complete Test Rig

### All Connections
```
┌─────────────────────────────────────────────────────────────────┐
│                        BREADBOARD                               │
│  ┌──────────┐                                                  │
│  │ TMP36    │                                                  │
│  │    VCC───┼───[Red]───5V (Arduino)                           │
│  │    VOUT──┼───[Yellow]───A0 (Arduino)                        │
│  │    GND───┼───[Black]───GND (Arduino)                        │
│  └──────────┘                                                  │
│                                                                 │
│  ┌──────────┐                                                  │
│  │ Status   │                                                  │
│  │   LED────┼───[Green]───[220Ω]───Pin 12 (Arduino)           │
│  │   GND────┼───[Black]───GND                                   │
│  └──────────┘                                                  │
│                                                                 │
│  ┌──────────┐                                                  │
│  │ Test LED │                                                  │
│  │   LED────┼───[Blue]───[220Ω]───Pin 13 (Arduino)            │
│  │   GND────┼───[Black]───GND                                   │
│  └──────────┘                                                  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ USB
                              ▼
                    ┌───────────────────┐
                    │   Raspberry Pi    │
                    │  (Runs Python)    │
                    └───────────────────┘
```

## Pinout Quick Reference

### Arduino Uno R3
```
                    USB
                     │
    ┌────────────────┼────────────────┐
    │                │                │
    │  [ ] IOREF    [ ]              │
    │  [ ] RESET    [ ]              │
    │  [ ] 3.3V     [ ]              │
    │  [ ] 5V       [ ]              │
    │  [ ] GND      [ ]              │
    │  [ ] GND      [ ]              │
    │  [ ] Vin      [ ]              │
    │                                 │
    │  A0 [ ] [ ] [ ] 5V              │
    │  A1 [ ] [ ] [ ] GND             │
    │  A2 [ ] [ ] [ ] Vin             │
    │  A3 [ ] [ ] [ ] AREF            │
    │  A4 [ ] [ ] [ ] SDA             │
    │  A5 [ ] [ ] [ ] SCL             │
    │                                 │
    │  D13[ ] [ ] [ ] D12             │
    │  3V [ ] [ ] [ ] D11 ~           │
    │  5V [ ] [ ] [ ] D10 ~           │
    │  GND[ ] [ ] [ ] D9  ~           │
    │  GND[ ] [ ] [ ] D8              │
    │  Vin[ ] [ ] [ ] D7              │
    │  A0 [ ] [ ] [ ] D6  ~           │
    │  A1 [ ] [ ] [ ] D5  ~           │
    │  A2 [ ] [ ] [ ] D4              │
    │  A3 [ ] [ ] [ ] D3  ~           │
    │  A4 [ ] [ ] [ ] D2              │
    │  A5 [ ] [ ] [ ] D1  TX◄───┐     │
    │                D0  RX─────┘     │
    │                                 │
    │    ┌─────────────────────┐      │
    │    │                     │      │
    │    │      POWER LED      │      │
    │    │    TX RX L LEDS     │      │
    │    │                     │      │
    │    └─────────────────────┘      │
    └─────────────────────────────────┘
```

### Raspberry Pi 40-Pin Header (Top View)
```
        ┌──────────────────────────────┐
   3.3V │ 1  ●                  ●  2   │ 5V
  GPIO2 │ 3  ●                  ●  4   │ 5V
  GPIO3 │ 5  ●                  ●  6   │ GND
  GPIO4 │ 7  ●                  ●  8   │ GPIO14 TX
    GND │ 9  ●                  ●  10  │ GPIO15 RX
 GPIO17 │ 11 ●                  ●  12  │ GPIO18
 GPIO27 │ 13 ●                  ●  14  │ GND
 GPIO22 │ 15 ●                  ●  16  │ GPIO23
  3.3V  │ 17 ●                  ●  18  │ GPIO24
 GPIO10 │ 19 ●                  ●  20  │ GND
  GPIO9 │ 21 ●                  ●  22  │ GPIO25
 GPIO11 │ 23 ●                  ●  24  │ GPIO8
    GND │ 25 ●                  ●  26  │ GPIO7
  GPIO0 │ 27 ●                  ●  28  │ GPIO1
  GPIO5 │ 29 ●                  ●  30  │ GND
  GPIO6 │ 31 ●                  ●  32  │ GPIO12
 GPIO13 │ 33 ●                  ●  34  │ GND
 GPIO19 │ 35 ●                  ●  36  │ GPIO16
 GPIO26 │ 37 ●                  ●  38  │ GPIO20
    GND │ 39 ●                  ●  40  │ GPIO21
        └──────────────────────────────┘
```

## Color Coding Reference

| Color  | Purpose          | Connects To          |
|--------|------------------|----------------------|
| Red    | Power (+5V)      | VCC, Vin             |
| Black  | Ground (GND)     | GND                  |
| Yellow | Analog Signal    | A0-A7                |
| Blue   | Digital Signal   | D2-D13               |
| Green  | Status/Control   | LEDs, Relays         |
| White  | Serial TX        | Pin 1 (Arduino)      |
| Orange | Serial RX        | Pin 0 (Arduino)      |

## Breadboard Layout Tips

1. **Power Rails**: Use red/blue strips for 5V and GND
2. **Signal Wires**: Keep digital and analog separate if possible
3. **Short Wires**: Shorter = less interference
4. **One Connection Per Hole**: Don't stack multiple wires in one hole
5. **Label**: Use tape to label complex connections

## Common Mistakes to Avoid

1. ❌ Connecting 5V Arduino TX directly to Pi GPIO
2. ❌ Forgetting common ground between Pi and Arduino
3. ❌ Reversing TX/RX (TX connects to RX, RX to TX)
4. ❌ Using wrong baudrate
5. ❌ Not enough power for both boards
