#!/usr/bin/env python3
"""Segunda varredura (outro tipo): redes Wi-Fi ao redor.
Roda no Termux, usa o adb local (emulator-5554 = o proprio celular),
mede nome, banda, canal e forca do sinal. Grava ~/varredura2.json.
"""
import subprocess, json, time, re

subprocess.run(["adb", "-s", "emulator-5554", "shell", "cmd", "wifi", "start-scan"],
               capture_output=True, timeout=20)
time.sleep(4)
saida = subprocess.run(["adb", "-s", "emulator-5554", "shell", "cmd", "wifi", "list-scan-results"],
                       capture_output=True, text=True, timeout=20).stdout

redes = []
for linha in saida.splitlines()[1:]:
    m = re.match(r"\s*([0-9a-f:]{17})\s+(\d+)\s+(-\d+)\s+[\d.,]+\s+(.*?)\s*(\[.*\])?\s*$", linha)
    if not m:
        continue
    bssid, freq, rssi, ssid, flags = m.groups()
    freq, rssi = int(freq), int(rssi)
    banda = "5 GHz" if freq > 4000 else "2.4 GHz"
    canal = (freq - 5000) // 5 if freq > 4000 else (freq - 2407) // 5
    redes.append({
        "ssid": ssid.strip() or "(oculta)",
        "bssid": bssid, "freq": freq, "banda": banda, "canal": canal,
        "rssi": rssi, "forca": max(0, min(100, (rssi + 95) * 2)),
        "seguranca": "aberta" if not flags or "PSK" not in flags and "SAE" not in flags else "com senha",
    })

redes.sort(key=lambda r: -r["rssi"])
json.dump({"quando": time.strftime("%d/%m/%Y %H:%M"), "redes": redes},
          open("/data/data/com.termux/files/home/varredura2.json", "w"), ensure_ascii=False)
print(f"Segunda varredura (redes ao redor): {len(redes)} rede(s)")
for r in redes[:12]:
    print(f'{r["ssid"]} | {r["banda"]} canal {r["canal"]} | {r["rssi"]} dBm | {r["seguranca"]}')
