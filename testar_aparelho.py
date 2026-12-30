#!/usr/bin/env python3
"""Testa e identifica um aparelho desconhecido da rede Wi-Fi.
Uso: python3 ~/testar_aparelho.py 192.168.1.19
Criado pela A.IvA no Termux em 29/12/2026.
"""
import socket, sys, concurrent.futures

PORTAS = {
    22: "SSH (computador/servidor)",
    53: "DNS (roteador)",
    80: "painel web",
    443: "painel web seguro",
    554: "RTSP (camera)",
    5000: "UPnP (camera/TV)",
    8001: "TV Samsung",
    8080: "painel web alternativo",
    9100: "impressora",
    62078: "iPhone/iPad",
}

def testar(ip, porta):
    s = socket.socket()
    s.settimeout(1.2)
    try:
        if s.connect_ex((ip, porta)) != 0:
            return None
        banner = ""
        try:
            if porta in (80, 8080, 8001):
                s.sendall(b"HEAD / HTTP/1.0\r\nHost: " + ip.encode() + b"\r\n\r\n")
            elif porta == 554:
                s.sendall(b"OPTIONS rtsp://" + ip.encode() + b"/ RTSP/1.0\r\nCSeq: 1\r\n\r\n")
            s.settimeout(1.0)
            banner = s.recv(300).decode("latin-1", "ignore").strip().splitlines()[0][:120]
        except Exception:
            pass
        return (porta, banner)
    finally:
        s.close()

def identificar(abertas):
    p = {x[0] for x in abertas}
    if 554 in p: return "Provavel CAMERA (porta de video RTSP aberta)"
    if 8001 in p: return "Provavel TV SAMSUNG"
    if 9100 in p: return "Provavel IMPRESSORA"
    if 62078 in p: return "Provavel iPHONE/iPAD"
    if 22 in p: return "Provavel COMPUTADOR/SERVIDOR (SSH)"
    if p & {80, 443, 8080}: return "Aparelho com painel web (camera, impressora ou rede)"
    if not p: return "Nenhuma porta respondeu: provavel CELULAR/NOTEBOOK em economia"
    return "Aparelho online, tipo ainda incerto"

def main():
    ip = sys.argv[1] if len(sys.argv) > 1 else ""
    if not ip.startswith("192.168."):
        print("Uso: python3 ~/testar_aparelho.py 192.168.1.19"); return
    print(f"Testando {ip} ...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        abertas = [r for r in ex.map(lambda p: testar(ip, p), PORTAS) if r]
    for porta, banner in sorted(abertas):
        print(f"  porta {porta} aberta - {PORTAS[porta]}" + (f" | {banner}" if banner else ""))
    if not abertas:
        print("  nenhuma porta conhecida aberta")
    print("Resultado:", identificar(abertas))

if __name__ == "__main__":
    main()
