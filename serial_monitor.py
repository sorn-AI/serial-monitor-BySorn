import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import serial
import serial.tools.list_ports
import threading
import time
from datetime import datetime


class SerialMonitor:
    def __init__(self, root):
        self.root = root
        self.root.title("Serial Monitor - Arduino/Embedded Debugger")
        self.root.geometry("900x700")

        self.serial_port = None
        self.is_connected = False
        self.read_thread = None
        self.running = False

        self.setup_ui()
        self.refresh_ports()

    def setup_ui(self):
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Connection Frame
        conn_frame = ttk.LabelFrame(main_frame, text="Connection Settings", padding="10")
        conn_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))

        # Port Selection
        ttk.Label(conn_frame, text="Port:").grid(row=0, column=0, padx=5, sticky=tk.W)
        self.port_combo = ttk.Combobox(conn_frame, width=15, state='readonly')
        self.port_combo.grid(row=0, column=1, padx=5)

        ttk.Button(conn_frame, text="Refresh", command=self.refresh_ports).grid(row=0, column=2, padx=5)

        # Baud Rate
        ttk.Label(conn_frame, text="Baud Rate:").grid(row=0, column=3, padx=5, sticky=tk.W)
        self.baud_combo = ttk.Combobox(conn_frame, width=10, state='readonly')
        self.baud_combo['values'] = ('300', '1200', '2400', '4800', '9600', '19200', '38400', '57600', '115200')
        self.baud_combo.set('9600')
        self.baud_combo.grid(row=0, column=4, padx=5)

        # Data Bits
        ttk.Label(conn_frame, text="Data Bits:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        self.databits_combo = ttk.Combobox(conn_frame, width=10, state='readonly')
        self.databits_combo['values'] = ('5', '6', '7', '8')
        self.databits_combo.set('8')
        self.databits_combo.grid(row=1, column=1, padx=5, pady=5)

        # Parity
        ttk.Label(conn_frame, text="Parity:").grid(row=1, column=3, padx=5, pady=5, sticky=tk.W)
        self.parity_combo = ttk.Combobox(conn_frame, width=10, state='readonly')
        self.parity_combo['values'] = ('None', 'Even', 'Odd', 'Mark', 'Space')
        self.parity_combo.set('None')
        self.parity_combo.grid(row=1, column=4, padx=5, pady=5)

        # Stop Bits
        ttk.Label(conn_frame, text="Stop Bits:").grid(row=2, column=0, padx=5, pady=5, sticky=tk.W)
        self.stopbits_combo = ttk.Combobox(conn_frame, width=10, state='readonly')
        self.stopbits_combo['values'] = ('1', '1.5', '2')
        self.stopbits_combo.set('1')
        self.stopbits_combo.grid(row=2, column=1, padx=5, pady=5)

        # Connect/Disconnect Button
        self.connect_btn = ttk.Button(conn_frame, text="Connect", command=self.toggle_connection)
        self.connect_btn.grid(row=2, column=3, columnspan=2, padx=5, pady=5, sticky=(tk.W, tk.E))

        # Status indicator
        self.status_label = ttk.Label(conn_frame, text="● Disconnected", foreground="red")
        self.status_label.grid(row=0, column=5, padx=10)

        # Receive Area
        receive_frame = ttk.LabelFrame(main_frame, text="Received Data", padding="10")
        receive_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))

        self.receive_text = scrolledtext.ScrolledText(receive_frame, height=20, width=80, wrap=tk.WORD)
        self.receive_text.pack(fill=tk.BOTH, expand=True)

        # Control buttons for receive area
        receive_controls = ttk.Frame(receive_frame)
        receive_controls.pack(fill=tk.X, pady=(5, 0))

        ttk.Button(receive_controls, text="Clear", command=self.clear_receive).pack(side=tk.LEFT, padx=5)
        ttk.Button(receive_controls, text="Save Log", command=self.save_log).pack(side=tk.LEFT, padx=5)

        self.autoscroll_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(receive_controls, text="Auto-scroll", variable=self.autoscroll_var).pack(side=tk.LEFT, padx=5)

        self.timestamp_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(receive_controls, text="Timestamp", variable=self.timestamp_var).pack(side=tk.LEFT, padx=5)

        self.hex_display_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(receive_controls, text="HEX Display", variable=self.hex_display_var).pack(side=tk.LEFT, padx=5)

        # Send Area
        send_frame = ttk.LabelFrame(main_frame, text="Send Data", padding="10")
        send_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))

        self.send_entry = ttk.Entry(send_frame, width=70)
        self.send_entry.pack(side=tk.LEFT, padx=(0, 5), fill=tk.X, expand=True)
        self.send_entry.bind('<Return>', lambda e: self.send_data())

        ttk.Button(send_frame, text="Send", command=self.send_data).pack(side=tk.LEFT, padx=5)

        # Line ending options
        ending_frame = ttk.Frame(send_frame)
        ending_frame.pack(side=tk.LEFT, padx=5)

        self.line_ending_var = tk.StringVar(value="\\n")
        ttk.Radiobutton(ending_frame, text="No line ending", variable=self.line_ending_var,
                       value="").pack(side=tk.LEFT)
        ttk.Radiobutton(ending_frame, text="\\n", variable=self.line_ending_var,
                       value="\\n").pack(side=tk.LEFT)
        ttk.Radiobutton(ending_frame, text="\\r\\n", variable=self.line_ending_var,
                       value="\\r\\n").pack(side=tk.LEFT)

        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)

    def refresh_ports(self):
        ports = serial.tools.list_ports.comports()
        port_list = [port.device for port in ports]
        self.port_combo['values'] = port_list
        if port_list:
            self.port_combo.current(0)
        else:
            self.port_combo.set('')

    def get_parity(self):
        parity_map = {
            'None': serial.PARITY_NONE,
            'Even': serial.PARITY_EVEN,
            'Odd': serial.PARITY_ODD,
            'Mark': serial.PARITY_MARK,
            'Space': serial.PARITY_SPACE
        }
        return parity_map[self.parity_combo.get()]

    def get_stopbits(self):
        stopbits_map = {
            '1': serial.STOPBITS_ONE,
            '1.5': serial.STOPBITS_ONE_POINT_FIVE,
            '2': serial.STOPBITS_TWO
        }
        return stopbits_map[self.stopbits_combo.get()]

    def toggle_connection(self):
        if not self.is_connected:
            self.connect()
        else:
            self.disconnect()

    def connect(self):
        try:
            port = self.port_combo.get()
            if not port:
                messagebox.showerror("Error", "Please select a port")
                return

            baud = int(self.baud_combo.get())
            databits = int(self.databits_combo.get())
            parity = self.get_parity()
            stopbits = self.get_stopbits()

            self.serial_port = serial.Serial(
                port=port,
                baudrate=baud,
                bytesize=databits,
                parity=parity,
                stopbits=stopbits,
                timeout=0.1
            )

            self.is_connected = True
            self.running = True

            # Start read thread
            self.read_thread = threading.Thread(target=self.read_serial, daemon=True)
            self.read_thread.start()

            # Update UI
            self.connect_btn.config(text="Disconnect")
            self.status_label.config(text="● Connected", foreground="green")
            self.port_combo.config(state='disabled')
            self.baud_combo.config(state='disabled')
            self.databits_combo.config(state='disabled')
            self.parity_combo.config(state='disabled')
            self.stopbits_combo.config(state='disabled')

            self.append_receive(f"Connected to {port} at {baud} baud\n", "system")

        except serial.SerialException as e:
            messagebox.showerror("Connection Error", f"Failed to connect: {str(e)}")
        except Exception as e:
            messagebox.showerror("Error", f"Unexpected error: {str(e)}")

    def disconnect(self):
        self.running = False

        if self.read_thread:
            self.read_thread.join(timeout=1)

        if self.serial_port and self.serial_port.is_open:
            self.serial_port.close()

        self.is_connected = False

        # Update UI
        self.connect_btn.config(text="Connect")
        self.status_label.config(text="● Disconnected", foreground="red")
        self.port_combo.config(state='readonly')
        self.baud_combo.config(state='readonly')
        self.databits_combo.config(state='readonly')
        self.parity_combo.config(state='readonly')
        self.stopbits_combo.config(state='readonly')

        self.append_receive("Disconnected\n", "system")

    def read_serial(self):
        while self.running and self.serial_port and self.serial_port.is_open:
            try:
                if self.serial_port.in_waiting > 0:
                    data = self.serial_port.read(self.serial_port.in_waiting)

                    if self.hex_display_var.get():
                        hex_str = ' '.join([f'{b:02X}' for b in data])
                        self.append_receive(hex_str + '\n', "data")
                    else:
                        try:
                            text = data.decode('utf-8', errors='replace')
                            self.append_receive(text, "data")
                        except:
                            self.append_receive(str(data) + '\n', "data")

                time.sleep(0.01)
            except serial.SerialException:
                self.root.after(0, self.disconnect)
                break
            except Exception as e:
                print(f"Read error: {e}")

    def append_receive(self, text, msg_type="data"):
        timestamp = ""
        if self.timestamp_var.get() and msg_type == "data":
            timestamp = f"[{datetime.now().strftime('%H:%M:%S.%f')[:-3]}] "

        self.receive_text.insert(tk.END, timestamp + text)

        if self.autoscroll_var.get():
            self.receive_text.see(tk.END)

    def send_data(self):
        if not self.is_connected or not self.serial_port:
            messagebox.showwarning("Warning", "Not connected to any port")
            return

        data = self.send_entry.get()
        if not data:
            return

        try:
            line_ending = self.line_ending_var.get()
            line_ending = line_ending.replace('\\n', '\n').replace('\\r', '\r')

            full_data = data + line_ending
            self.serial_port.write(full_data.encode('utf-8'))

            self.send_entry.delete(0, tk.END)
            self.append_receive(f">>> {data}\n", "sent")

        except Exception as e:
            messagebox.showerror("Send Error", f"Failed to send data: {str(e)}")

    def clear_receive(self):
        self.receive_text.delete(1.0, tk.END)

    def save_log(self):
        content = self.receive_text.get(1.0, tk.END)
        if not content.strip():
            messagebox.showinfo("Info", "No data to save")
            return

        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            initialfile=f"serial_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        )

        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(content)
                messagebox.showinfo("Success", f"Log saved to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save log: {str(e)}")

    def on_closing(self):
        if self.is_connected:
            self.disconnect()
        self.root.destroy()


def main():
    root = tk.Tk()
    app = SerialMonitor(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()


if __name__ == "__main__":
    main()
