# Serial Monitor - Arduino/Embedded Debugger

A user-friendly Serial Monitor built with Python for testing and debugging Arduino and other embedded projects.

## Features

- **Easy-to-use GUI** - Clean interface built with tkinter
- **Flexible Configuration** - Support for multiple baud rates (300 to 115200)
- **Customizable Serial Settings** - Configure data bits, parity, and stop bits
- **Real-time Monitoring** - Live display of incoming serial data
- **Data Transmission** - Send commands to your embedded device
- **Multiple Line Endings** - Support for no ending, \n, or \r\n
- **Timestamp Display** - Optional timestamps for received data
- **HEX Display Mode** - View data in hexadecimal format
- **Auto-scroll** - Automatically scroll to latest data
- **Data Logging** - Save received data to text files
- **Port Auto-detection** - Automatically detect available serial ports

## Installation

1. Install Python 3.7 or higher
2. Install required dependencies:

```bash
pip install -r requirements.txt
```

Or manually install:

```bash
pip install pyserial
```

## Usage

Run the application:

```bash
python serial_monitor.py
```

### Basic Steps:

1. **Select Port** - Choose your Arduino/device COM port from the dropdown
2. **Configure Settings** - Set baud rate (default: 9600) and other serial parameters
3. **Connect** - Click the "Connect" button
4. **Monitor Data** - View incoming data in the receive window
5. **Send Commands** - Type in the send box and press Enter or click Send
6. **Save Logs** - Click "Save Log" to export received data

## Configuration Options

### Baud Rates
- 300, 1200, 2400, 4800, 9600, 19200, 38400, 57600, 115200

### Data Bits
- 5, 6, 7, 8 (default: 8)

### Parity
- None (default), Even, Odd, Mark, Space

### Stop Bits
- 1 (default), 1.5, 2

### Line Endings
- No line ending
- \n (Newline)
- \r\n (Carriage Return + Newline)

## Features in Detail

### Received Data Window
- Displays all incoming serial data
- Auto-scroll option to follow latest data
- Timestamp display for debugging
- HEX display mode for binary data
- Clear button to reset the display

### Send Data
- Send text commands to your device
- Press Enter or click Send button
- Choose appropriate line ending for your device
- Sent data is echoed in the receive window with ">>>" prefix

### Data Logging
- Save all received data to a text file
- Automatic timestamp in filename
- Preserves all data including timestamps if enabled

## Example Arduino Code

Test the serial monitor with this simple Arduino sketch:

```cpp
void setup() {
  Serial.begin(9600);
  Serial.println("Arduino Serial Monitor Test");
}

void loop() {
  // Echo received data
  if (Serial.available() > 0) {
    String received = Serial.readStringUntil('\n');
    Serial.print("Echo: ");
    Serial.println(received);
  }

  // Send periodic messages
  static unsigned long lastTime = 0;
  if (millis() - lastTime > 2000) {
    Serial.print("Uptime: ");
    Serial.print(millis() / 1000);
    Serial.println(" seconds");
    lastTime = millis();
  }
}
```

## Troubleshooting

**Port not showing up?**
- Check USB cable connection
- Install necessary drivers for your device
- Click "Refresh" button to update port list

**Connection failed?**
- Ensure the port is not used by another application
- Check baud rate matches your device
- Try unplugging and replugging the device

**Garbled text?**
- Verify baud rate matches your device settings
- Check data bits, parity, and stop bits configuration

## License

MIT License - Feel free to use and modify for your projects
