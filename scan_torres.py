#!/usr/bin/env python3
"""Scan de torres da rede movel (criado no Termux pela A.IvA).
Le a celula atual e vizinhas via adb local: operadora, tecnologia,
banda, PCI/TAC/CI, forca e qualidade do sinal, com leitura de seguranca
(queda para 2G, roaming, somente emergencia). Gera ~/scan_torres.json.
Uso: python3 ~/scan_torres.py
"""
import subprocess, json, time, re, os

saida = subprocess.run(
    ["adb", "-s", "emulator-5554", "shell", "dumpsys", "telephony.registry"],
    capture_output=True, text=True, timeout=30).stdout

def primeiro(padrao, texto, padrao_vazio=""):
    m = re.search(padrao, texto)
    return m.group(1) if m else padrao_vazio

operadora = primeiro(r"mOperatorAlphaLong=([^,]+)", saida, "desconhecida")
tecnologia = primeiro(r"getRilDataRadioTechnology=\d+\((\w+)\)", saida, "?")
agregacao = "isUsingCarrierAggregation=true" in saida
roaming = "mIsDataRoamingFromRegistration=true" in saida
primeiro_estado = saida.split("mVoiceActivationState")[0]
emergencia = "mIsEmergencyOnly=true" in primeiro_estado

celulas = {}
for m in re.finditer(
        r"CellIdentityLte:\{\s*mCi=(\d+) mPci=(\d+) mTac=(\d+) mEarfcn=(\d+) "
        r"mBands=\[([\d, ]*)\] mBandwidth=(\d+) mMcc=(\d+) mMnc=(\d+)", saida):
    ci, pci, tac, earfcn, bandas, bw, mcc, mnc = m.groups()
    if int(ci) < 1000000 or int(pci) > 503:
        continue
    celulas[ci] = {"ci": ci, "pci": int(pci), "tac": int(tac),
                   "earfcn": int(earfcn), "bandas": bandas.strip(),
                   "largura_mhz": int(bw) // 1000, "mcc": mcc, "mnc": mnc,
                   "enodeb": int(ci) // 256, "setor": int(ci) % 256}
for m in re.finditer(r"CellIdentityNr:\{[^}]*mPci=(\d+)[^}]*mNrarfcn=(\d+)", saida):
    pci, arfcn = m.groups()
    celulas.setdefault("nr" + pci, {"ci": "NR", "pci": int(pci), "tac": "-",
                                    "earfcn": int(arfcn), "bandas": "5G NR",
                                    "largura_mhz": "-", "mcc": "-", "mnc": "-",
                                    "enodeb": "-", "setor": "-"})

sinal = {
    "rsrp": int(primeiro(r"mLte=CellSignalStrengthLte: rssi=(-?\d+) rsrp=(-?\d+)", saida, "0") or 0)
            if re.search(r"rsrp=(-?\d+)", saida) else None,
}
m = re.search(r"mLte=CellSignalStrengthLte: rssi=(-?\d+) rsrp=(-?\d+) rsrq=(-?\d+) rssnr=(-?\d+).*?level=(\d+)", saida)
if m:
    sinal = {"rssi": int(m.group(1)), "rsrp": int(m.group(2)),
             "rsrq": int(m.group(3)), "sinr": int(m.group(4)), "nivel": int(m.group(5))}
m = re.search(r"mNr=CellSignalStrengthNr:\{.*?ssRsrp = (-?\d+).*?ssSinr = (-?\d+).*?level = (\d+)", saida)
nr = {"rsrp": int(m.group(1)), "sinr": int(m.group(2)), "nivel": int(m.group(3))} if m else None

def qualidade(rsrp):
    if rsrp is None: return "sem leitura"
    if rsrp >= -80: return "excelente"
    if rsrp >= -90: return "bom"
    if rsrp >= -100: return "fraco"
    return "muito fraco"

alertas = []
if tecnologia in ("GSM", "GPRS", "EDGE"):
    alertas.append({"severidade": "alta", "titulo": "Rede caiu para 2G (" + tecnologia + ")",
                    "recomendacao": "2G e fraco em seguranca; se nao pediu, pode ser torre falsa ou cobertura ruim. Force LTE/5G nas configuracoes."})
else:
    alertas.append({"severidade": "ok", "titulo": "Tecnologia atual: " + tecnologia,
                    "recomendacao": "LTE/5G tem criptografia e autenticacao melhores que 2G."})
if roaming:
    alertas.append({"severidade": "media", "titulo": "Em roaming",
                    "recomendacao": "Confira custos e se a operadora e a esperada."})
if emergencia:
    alertas.append({"severidade": "alta", "titulo": "Somente emergencia",
                    "recomendacao": "Sem registro normal na operadora; verifique chip e cobertura."})
if agregacao:
    alertas.append({"severidade": "ok", "titulo": "Agregacao de portadoras ativa",
                    "recomendacao": "Celular somando bandas para mais velocidade."})
if nr and nr["rsrp"] > -100:
    alertas.append({"severidade": "ok", "titulo": "Sinal 5G NR presente",
                    "recomendacao": f'NR RSRP {nr["rsrp"]} dBm, SINR {nr["sinr"]} dB.'})

dados = {"quando": time.strftime("%d/%m/%Y %H:%M"), "operadora": operadora,
         "tecnologia": tecnologia, "agregacao": agregacao, "roaming": roaming,
         "celulas": list(celulas.values()), "sinal": sinal, "nr": nr,
         "qualidade": qualidade(sinal.get("rsrp")), "alertas": alertas}
json.dump(dados, open(os.path.expanduser("~/scan_torres.json"), "w"), ensure_ascii=False)
print(f'Torres: {operadora} {tecnologia}, {len(celulas)} celula(s), sinal {dados["qualidade"]} '
      f'(RSRP {sinal.get("rsrp")} dBm, RSRQ {sinal.get("rsrq")} dB, SINR {sinal.get("sinr")} dB)')
for c in dados["celulas"]:
    print(f'  banda {c["bandas"]} | PCI {c["pci"]} | TAC {c["tac"]} | CI {c["ci"]} | eNodeB {c["enodeb"]} setor {c["setor"]}')
for a in alertas:
    print(f'[{a["severidade"]}] {a["titulo"]}')
