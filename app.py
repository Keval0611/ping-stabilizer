import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import threading
import time
import re
import sys
import ctypes

# Target servers for low-latency testing
SERVERS = {
    "Cloudflare (1.1.1.1)": "1.1.1.1",
    "Google DNS (8.8.8.8)": "8.8.8.8",
    "Valorant NA East (Ashburn)": "192.207.0.1",
    "Custom Target": ""
}

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

class PingStabilizerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PingStabilizer // Tactical Network HUD")
        self.root.geometry("620x520")
        self.root.configure(bg="#0a0e17")
        self.root.resizable(False, False)

        self.monitoring = False
        self.ping_history = []
        self.last_rtt = 0.0

        self.setup_ui()

    def setup_ui(self):
        # Header Banner
        header = tk.Frame(self.root, bg="#111927", height=50)
        header.pack(fill="x")
        
        title_label = tk.Label(
            header, 
            text="PING_STABILIZER // v1.0", 
            font=("Courier", 14, "bold"), 
            fg="#00f0ff", 
            bg="#111927"
        )
        title_label.pack(side="left", padx=15, pady=10)

        admin_status = "ADMIN: ACTIVE" if is_admin() else "ADMIN: REQUIRED FOR OPTIMIZATION"
        admin_color = "#00ff9d" if is_admin() else "#ff0055"
        tk.Label(
            header, 
            text=admin_status, 
            font=("Courier", 9, "bold"), 
            fg=admin_color, 
            bg="#111927"
        ).pack(side="right", padx=15)

        # Control Panel
        control_frame = tk.Frame(self.root, bg="#0a0e17")
        control_frame.pack(fill="x", padx=15, pady=10)

        tk.Label(control_frame, text="TARGET NODE:", font=("Courier", 10), fg="#94a3b8", bg="#0a0e17").grid(row=0, column=0, sticky="w")
        self.server_choice = ttk.Combobox(control_frame, values=list(SERVERS.keys()), state="readonly", width=26)
        self.server_choice.current(0)
        self.server_choice.grid(row=0, column=1, padx=5, pady=5)

        self.custom_ip = tk.Entry(control_frame, bg="#111927", fg="#ffffff", insertbackground="#00f0ff", font=("Courier", 10), width=16)
        self.custom_ip.grid(row=0, column=2, padx=5)
        self.custom_ip.insert(0, "1.1.1.1")

        self.server_choice.bind("<<ComboboxSelected>>", self.on_server_select)

        # Action Buttons
        self.btn_monitor = tk.Button(
            control_frame, 
            text="START MONITOR", 
            font=("Courier", 10, "bold"), 
            bg="#00f0ff", 
            fg="#000000", 
            command=self.toggle_monitor,
            width=15
        )
        self.btn_monitor.grid(row=0, column=3, padx=10)

        # Live Telemetry Cards
        stats_frame = tk.Frame(self.root, bg="#0a0e17")
        stats_frame.pack(fill="x", padx=15, pady=5)

        self.card_rtt = self.create_metric_card(stats_frame, "CURRENT PING", "-- ms", "#00f0ff", 0)
        self.card_jitter = self.create_metric_card(stats_frame, "DELTA JITTER", "-- ms", "#ff0055", 1)
        self.card_status = self.create_metric_card(stats_frame, "NETWORK STATE", "IDLE", "#ffd000", 2)

        # Optimization Panel
        opt_frame = tk.LabelFrame(
            self.root, 
            text=" TACTICAL OS OPTIMIZATIONS ", 
            font=("Courier", 10, "bold"), 
            fg="#00f0ff", 
            bg="#0a0e17", 
            padx=10, 
            pady=10
        )
        opt_frame.pack(fill="x", padx=15, pady=10)

        tk.Button(
            opt_frame, 
            text="DISABLE WI-FI BACKGROUND SCANS (KILL SPIKES)", 
            font=("Courier", 9, "bold"), 
            bg="#111927", 
            fg="#00f0ff", 
            activebackground="#00f0ff",
            command=self.apply_wifi_lock
        ).pack(fill="x", pady=3)

        tk.Button(
            opt_frame, 
            text="RESTORE WI-FI SCANNING (DEFAULT)", 
            font=("Courier", 9), 
            bg="#111927", 
            fg="#94a3b8", 
            command=self.restore_wifi
        ).pack(fill="x", pady=3)

        # Terminal Output Log
        log_frame = tk.Frame(self.root, bg="#0a0e17")
        log_frame.pack(fill="both", expand=True, padx=15, pady=5)

        self.log_text = tk.Text(
            log_frame, 
            bg="#05070a", 
            fg="#00ff9d", 
            font=("Courier", 9), 
            height=8, 
            relief="solid", 
            bd=1
        )
        self.log_text.pack(fill="both", expand=True)
        self.log("TACTICAL LOG INITIALIZED. Ready for telemetry stream.")

    def create_metric_card(self, parent, title, default_val, color, col):
        frame = tk.Frame(parent, bg="#111927", bd=1, relief="solid")
        frame.grid(row=0, column=col, sticky="nsew", padx=4)
        parent.grid_columnconfigure(col, weight=1)

        tk.Label(frame, text=title, font=("Courier", 8), fg="#94a3b8", bg="#111927").pack(pady=(5, 0))
        val_label = tk.Label(frame, text=default_val, font=("Courier", 16, "bold"), fg=color, bg="#111927")
        val_label.pack(pady=(0, 5))
        return val_label

    def on_server_select(self, event):
        choice = self.server_choice.get()
        ip = SERVERS.get(choice, "")
        if ip:
            self.custom_ip.delete(0, tk.END)
            self.custom_ip.insert(0, ip)

    def log(self, message):
        timestamp = time.strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)

    def toggle_monitor(self):
        if not self.monitoring:
            self.monitoring = True
            self.btn_monitor.config(text="STOP MONITOR", bg="#ff0055", fg="#ffffff")
            target = self.custom_ip.get().strip()
            self.log(f"Initiating ICMP probe stream to {target}...")
            threading.Thread(target=self.ping_loop, args=(target,), daemon=True).start()
        else:
            self.monitoring = False
            self.btn_monitor.config(text="START MONITOR", bg="#00f0ff", fg="#000000")
            self.log("Telemetry stream halted.")

    def ping_loop(self, host):
        pattern = re.compile(r"time[=<](\d+)ms")
        while self.monitoring:
            try:
                output = subprocess.check_output(
                    f"ping -n 1 -w 1000 {host}", 
                    shell=True, 
                    stderr=subprocess.STDOUT, 
                    universal_newlines=True
                )
                match = pattern.search(output)
                if match:
                    rtt = float(match.group(1))
                    jitter = abs(rtt - self.last_rtt) if self.last_rtt > 0 else 0.0
                    self.last_rtt = rtt

                    status_text = "STABLE" if jitter < 15 else "JITTER SPIKE"
                    status_color = "#00ff9d" if jitter < 15 else "#ff0055"

                    self.card_rtt.config(text=f"{rtt:.0f} ms")
                    self.card_jitter.config(text=f"{jitter:.0f} ms")
                    self.card_status.config(text=status_text, fg=status_color)
                    self.log(f"Probe -> RTT: {rtt}ms | Jitter: {jitter}ms [{status_text}]")
                else:
                    self.card_status.config(text="PACKET LOSS", fg="#ff0055")
                    self.log("Probe timed out / Packet lost.")
            except Exception:
                self.card_status.config(text="UNREACHABLE", fg="#ff0055")
                self.log(f"Host {host} unreachable.")

            time.sleep(1)

    def apply_wifi_lock(self):
        if not is_admin():
            messagebox.showwarning("Admin Required", "Run this tool as Administrator to alter WLAN adapter auto-config.")
            return
        cmd = 'netsh wlan set autoconfig enabled=no interface="Wi-Fi"'
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if res.returncode == 0:
            self.log("WLAN AutoConfig disabled. Background roaming scans halted.")
            messagebox.showinfo("Success", "Wi-Fi background scans disabled. Ping spikes suppressed.")
        else:
            self.log(f"Execution Error: {res.stderr}")

    def restore_wifi(self):
        if not is_admin():
            messagebox.showwarning("Admin Required", "Run this tool as Administrator.")
            return
        cmd = 'netsh wlan set autoconfig enabled=yes interface="Wi-Fi"'
        subprocess.run(cmd, shell=True)
        self.log("WLAN AutoConfig restored to default OS settings.")
        messagebox.showinfo("Restored", "Wi-Fi scanning returned to default.")

if __name__ == "__main__":
    root = tk.Tk()
    app = PingStabilizerApp(root)
    root.mainloop()