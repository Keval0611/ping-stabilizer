# ping-stabilizer

A lightweight desktop telemetry tool and network optimizer designed to detect latency spikes, track moving packet jitter, and suppress Wi-Fi background scanning anomalies during competitive gaming sessions.

## Key Features
- **High-Precision Telemetry:** Tracks real-time Round-Trip Times (RTT), delta jitter, and packet loss metrics.
- **WLAN AutoConfig Lock:** Suppresses periodic 60-second Windows BSSID roaming scans that induce 150ms+ latency spikes.
- **Pre-Configured Game Node Targets:** Built-in profiles for DNS providers and regional gaming edge endpoints.

## Architecture
- **Telemetry Engine:** Sub-process ICMP/UDP socket probes with real-time regex parsing.
- **UI Framework:** Dark-mode tactical HUD built with Tkinter.
- **Platform:** Windows (Win32 / `netsh` interface control).

## Usage
1. Clone repository:
   ```bash
   git clone [https://github.com/keval0611/ping-stabilizer.git](https://github.com/keval0611/ping-stabilizer.git)
   cd ping-stabilizer
   ```
2. Run tool (Administrator recommended for adapter tuning):
   ```bash
   python app.py
   ```
