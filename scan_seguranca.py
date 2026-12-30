#!/usr/bin/env python3
"""Scan de seguranca defensivo da propria rede (criado no Termux pela A.IvA).
Audita aparelhos conhecidos: portas de risco, cabecalhos HTTP do roteador,
UPnP e redes Wi-Fi abertas ao redor. Gera ~/scan_seguranca.json com
achados, severidade, recomendacoes e nota de risco. Nao tenta senhas.
Uso: python3 ~/scan_seguranca.py
"""
import socket, json, time, concurrent.futures, urllib.request, os

APARELHOS = ["192.168.1.1", "192.168.1.2", "192.168.1.4", "192.168.1.7",
             "192.168.1.19", "192.168.1.24", "192.168.1.25", "192.168.1.34"]
PORTAS_RISCO = {
    21: ("alta", "FTP aberto", "FTP manda senha sem criptografia. Desative ou troque por SFTP."),
    23: ("critica", "Telnet aberto", "Telnet e texto puro. Desative imediatamente."),
    445: ("alta", "SMB aberto", "Compartilhamento Windows exposto. Restrinja a rede local."),
    3389: ("alta", "RDP aberto", "Area de trabalho remota exposta. Use VPN ou desative."),
    554: ("media", "RTSP (camera) aberto", "Confira se a camera tem senha forte e firmware atual."),
    5000: ("media", "UPnP aberto", "UPnP pode abrir portas sozinho. Desative no roteador se nao usar."),
    80: ("baixa", "Painel HTTP sem criptografia", "Prefira HTTPS quando o aparelho oferecer."),
    22: ("baixa", "SSH aberto", "Mantenha senha forte ou chave, e firmware atual."),
    53: ("baixa", "DNS respondendo", "Normal no roteador; em outro aparelho, investigue."),
    8080: ("media", "Painel web alternativo", "Confira o que e e se tem senha forte."),
    8001: ("baixa", "Controle de TV aberto", "Normal na TV Samsung; qualquer um na rede pode controlar."),
    9100: ("media", "Impressora aberta", "Restrinja quem pode imprimir na rede."),
}
achados = []

def registrar(severidade, titulo, onde, recomendacao):
    achados.append({"severidade": severidade, "titulo": titulo,
                    "onde": onde, "recomendacao": recomendacao})

def porta_aberta(ip, porta):
    s = socket.socket(); s.settimeout(0.9)
    try:
        return s.connect_ex((ip, porta)) == 0
    finally:
        s.close()

# 1) Portas de risco nos aparelhos conhecidos
tarefas = [(ip, p) for ip in APARELHOS for p in PORTAS_RISCO]
with concurrent.futures.ThreadPoolExecutor(max_workers=40) as ex:
    resultados = list(ex.map(lambda t: (t[0], t[1], porta_aberta(*t)), tarefas))
abertas = {}
for ip, porta, aberta in resultados:
    if aberta:
        abertas.setdefault(ip, []).append(porta)
        sev, titulo, rec = PORTAS_RISCO[porta]
        registrar(sev, titulo, f"{ip}:{porta}", rec)

# 2) Cabecalhos de seguranca do painel do roteador
try:
    req = urllib.request.Request("http://192.168.1.1/", method="GET")
    with urllib.request.urlopen(req, timeout=6) as resp:
        cab = {k.lower(): v for k, v in resp.headers.items()}
    for nome, titulo in [("x-frame-options", "Protecao contra clique embutido (X-Frame-Options)"),
                         ("x-content-type-options", "Protecao de tipo de conteudo"),
                         ("content-security-policy", "Politica de seguranca de conteudo (CSP)")]:
        if nome in cab:
            registrar("ok", titulo + ": presente", "192.168.1.1", "Nada a fazer.")
        else:
            registrar("baixa", titulo + ": ausente", "192.168.1.1",
                      "Atualize o firmware do roteador.")
    registrar("media", "Painel do roteador em HTTP (sem cadeado)", "192.168.1.1",
              "So acesse de dentro de casa e com senha forte; nunca exponha o painel a internet.")
except Exception as e:
    registrar("baixa", "Nao consegui ler o painel do roteador", "192.168.1.1", str(e)[:80])

# 3) Redes Wi-Fi abertas ao redor (da segunda varredura)
try:
    dados = json.load(open(os.path.expanduser("~/varredura2.json"), encoding="utf-8"))
    abertas_wifi = [r for r in dados["redes"] if r["seguranca"] == "aberta"]
    if abertas_wifi:
        for r in abertas_wifi:
            registrar("media", "Rede Wi-Fi aberta ao redor: " + r["ssid"],
                      f'{r["banda"]} canal {r["canal"]}',
                      "Nao conecte nela; trafego sem senha pode ser lido.")
    else:
        registrar("ok", "Nenhuma rede Wi-Fi aberta ao redor", "vizinhanca", "Nada a fazer.")
    registrar("ok", f'{len(dados["redes"])} redes ao redor mapeadas', "vizinhanca",
              "Use canal pouco disputado no seu roteador para sinal melhor.")
except Exception:
    pass

# 4) Nota de risco
pesos = {"critica": 30, "alta": 18, "media": 8, "baixa": 3, "ok": 0}
nota = max(0, 100 - sum(pesos[a["severidade"]] for a in achados))
ordem = {"critica": 0, "alta": 1, "media": 2, "baixa": 3, "ok": 4}
achados.sort(key=lambda a: ordem[a["severidade"]])
saida = {"quando": time.strftime("%d/%m/%Y %H:%M"), "nota": nota,
         "portas_abertas": abertas, "achados": achados}
json.dump(saida, open(os.path.expanduser("~/scan_seguranca.json"), "w"), ensure_ascii=False)
print(f"Scan de seguranca: nota {nota}/100, {len(achados)} achado(s)")
for a in achados:
    print(f'[{a["severidade"]}] {a["titulo"]} ({a["onde"]})')
