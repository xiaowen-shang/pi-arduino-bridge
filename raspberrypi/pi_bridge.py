#!/usr/bin/env python3
"""
Pi-Arduino Bridge

A Python bridge for Raspberry Pi to communicate with Arduino via serial.

Usage:
    python pi_bridge.py              # Interactive mode
    python pi_bridge.py --led-on     # Turn on built-in LED
    python pi_bridge.py --led-off    # Turn off built-in LED
    python pi_bridge.py --read-a0    # Read analog pin A0
"""

import sys
import time
import json
import argparse
import serial
import serial.tools.list_ports
from typing import Optional, Dict, Any


class ArduinoBridge:
    """Serial bridge for Raspberry Pi and Arduino communication."""
    
    DEFAULT_BAUDRATE = 115200
    DEFAULT_TIMEOUT = 2
    
    def __init__(self, port: Optional[str] = None, baudrate: int = DEFAULT_BAUDRATE):
        """
        Initialize Arduino bridge.
        
        Args:
            port: Serial port (auto-detect if None)
            baudrate: Serial baudrate (default 115200)
        """
        self.port = port or self._find_arduino_port()
        self.baudrate = baudrate
        self.serial: Optional[serial.Serial] = None
        
    def _find_arduino_port(self) -> str:
        """Auto-detect Arduino serial port."""
        # Common Arduino port patterns
        ports = list(serial.tools.list_ports.comports())
        
        for port in ports:
            # Check for Arduino VID:PID
            if 'arduino' in port.description.lower() or \
               'ch340' in port.description.lower() or \
               'ftdi' in port.description.lower() or \
               'usb' in port.device.lower():
                print(f"Found Arduino on port: {port.device}")
                return port.device
        
        # Default ports for different platforms
        import platform
        if platform.system() == 'Linux':
            # Try common Linux UART ports
            for p in ['/dev/ttyUSB0', '/dev/ttyACM0', '/dev/ttyAMA0', '/dev/serial0']:
                if self._port_exists(p):
                    return p
            return '/dev/ttyUSB0'
        elif platform.system() == 'Darwin':  # macOS
            return '/dev/cu.usbserial'
        else:
            return 'COM3'
    
    def _port_exists(self, port: str) -> bool:
        """Check if serial port exists."""
        try:
            import os
            return os.path.exists(port)
        except:
            return False
    
    def connect(self) -> bool:
        """Connect to Arduino."""
        try:
            self.serial = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=self.DEFAULT_TIMEOUT,
                write_timeout=self.DEFAULT_TIMEOUT
            )
            # Wait for Arduino to reset
            time.sleep(2)
            # Flush buffers
            self.serial.reset_input_buffer()
            self.serial.reset_output_buffer()
            print(f"Connected to Arduino on {self.port} @ {self.baudrate} baud")
            return True
        except serial.SerialException as e:
            print(f"Failed to connect: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from Arduino."""
        if self.serial and self.serial.is_open:
            self.serial.close()
            print("Disconnected from Arduino")
    
    def send_command(self, command: Dict[str, Any]) -> Optional[Dict]:
        """
        Send JSON command to Arduino.
        
        Args:
            command: Dictionary with command data
            
        Returns:
            Response dictionary or None on error
        """
        if not self.serial or not self.serial.is_open:
            print("Not connected to Arduino")
            return None
        
        # Send command
        json_str = json.dumps(command)
        self.serial.write((json_str + '\n').encode())
        self.serial.flush()
        
        # Read response
        try:
            response_line = self.serial.readline().decode().strip()
            if response_line:
                return json.loads(response_line)
        except json.JSONDecodeError as e:
            print(f"Invalid JSON response: {response_line}")
        except Exception as e:
            print(f"Error reading response: {e}")
        
        return None
    
    def led_on(self, pin: int = 13) -> bool:
        """Turn LED on."""
        response = self.send_command({
            "type": "command",
            "action": "led_on",
            "pin": pin
        })
        return response is not None and response.get("status") == "ok"
    
    def led_off(self, pin: int = 13) -> bool:
        """Turn LED off."""
        response = self.send_command({
            "type": "command",
            "action": "led_off",
            "pin": pin
        })
        return response is not None and response.get("status") == "ok"
    
    def read_analog(self, pin: int = 0) -> Optional[int]:
        """Read analog pin value."""
        response = self.send_command({
            "type": "command",
            "action": "read_analog",
            "pin": pin
        })
        if response and response.get("status") == "ok":
            return response.get("data", {}).get("value")
        return None
    
    def read_digital(self, pin: int = 7) -> Optional[int]:
        """Read digital pin value."""
        response = self.send_command({
            "type": "command",
            "action": "read_digital",
            "pin": pin
        })
        if response and response.get("status") == "ok":
            return response.get("data", {}).get("value")
        return None
    
    def set_pwm(self, pin: int, value: int) -> bool:
        """Set PWM value (0-255)."""
        response = self.send_command({
            "type": "command",
            "action": "set_pwm",
            "pin": pin,
            "value": max(0, min(255, value))
        })
        return response is not None and response.get("status") == "ok"
    
    def ping(self) -> bool:
        """Test connection with ping."""
        response = self.send_command({
            "type": "command",
            "action": "ping"
        })
        return response is not None and response.get("data") == "pong"


def interactive_mode(bridge: ArduinoBridge):
    """Run interactive command shell."""
    print("\n=== Pi-Arduino Bridge Interactive Mode ===")
    print("Commands: on, off, pwm <pin> <value>, read <pin>, analog <pin>, ping, quit\n")
    
    while True:
        try:
            cmd = input("> ").strip().lower().split()
            if not cmd:
                continue
            
            if cmd[0] == "quit" or cmd[0] == "exit":
                break
            elif cmd[0] == "on":
                pin = int(cmd[1]) if len(cmd) > 1 else 13
                if bridge.led_on(pin):
                    print(f"LED on pin {pin}: ON")
                else:
                    print("Failed")
            elif cmd[0] == "off":
                pin = int(cmd[1]) if len(cmd) > 1 else 13
                if bridge.led_off(pin):
                    print(f"LED on pin {pin}: OFF")
                else:
                    print("Failed")
            elif cmd[0] == "pwm":
                if len(cmd) >= 3:
                    pin = int(cmd[1])
                    value = int(cmd[2])
                    if bridge.set_pwm(pin, value):
                        print(f"PWM pin {pin}: {value}")
                    else:
                        print("Failed")
                else:
                    print("Usage: pwm <pin> <value>")
            elif cmd[0] == "read":
                pin = int(cmd[1]) if len(cmd) > 1 else 7
                value = bridge.read_digital(pin)
                print(f"Digital pin {pin}: {value}")
            elif cmd[0] == "analog":
                pin = int(cmd[1]) if len(cmd) > 1 else 0
                value = bridge.read_analog(pin)
                print(f"Analog pin A{pin}: {value}")
            elif cmd[0] == "ping":
                if bridge.ping():
                    print("Pong! Connection OK")
                else:
                    print("No response")
            else:
                print(f"Unknown command: {cmd[0]}")
                
        except KeyboardInterrupt:
            print("\nUse 'quit' to exit")
        except Exception as e:
            print(f"Error: {e}")


def main():
    parser = argparse.ArgumentParser(description="Pi-Arduino Serial Bridge")
    parser.add_argument("--port", "-p", help="Serial port (auto-detect if not specified)")
    parser.add_argument("--baud", "-b", type=int, default=115200, help="Baudrate (default: 115200)")
    parser.add_argument("--led-on", action="store_true", help="Turn LED on")
    parser.add_argument("--led-off", action="store_true", help="Turn LED off")
    parser.add_argument("--pin", type=int, default=13, help="Pin number (default: 13)")
    parser.add_argument("--read-a0", action="store_true", help="Read analog pin A0")
    parser.add_argument("--pwm", type=int, help="Set PWM value (0-255)")
    parser.add_argument("--pwm-pin", type=int, default=9, help="PWM pin (default: 9)")
    
    args = parser.parse_args()
    
    # Create bridge
    bridge = ArduinoBridge(port=args.port, baudrate=args.baud)
    
    # Connect
    if not bridge.connect():
        sys.exit(1)
    
    try:
        # Check for command line actions
        if args.led_on:
            if bridge.led_on(args.pin):
                print(f"LED on pin {args.pin}: ON")
        elif args.led_off:
            if bridge.led_off(args.pin):
                print(f"LED on pin {args.pin}: OFF")
        elif args.read_a0:
            value = bridge.read_analog(0)
            print(f"Analog A0: {value}")
        elif args.pwm is not None:
            if bridge.set_pwm(args.pwm_pin, args.pwm):
                print(f"PWM pin {args.pwm_pin}: {args.pwm}")
        else:
            # Interactive mode
            interactive_mode(bridge)
    finally:
        bridge.disconnect()


if __name__ == "__main__":
    main()
