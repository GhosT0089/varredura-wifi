#!/usr/bin/env python3
"""Aplica o scan de torres (scan_torres.py, via Termux) na interface."""
import pathlib, json, html

p = pathlib.Path("index.html"); s = p.read_text(encoding="utf-8")
d = json.load(open("/data/data/com.termux/files/home/scan_torres.json", encoding="utf-8"))
assert "btnScan4" not in s

css = """
      /* ---------- scan de torres (criado via Termux) ---------- */
      #scan4{display:none}
      #scan4.on{display:block;animation:aivaFadeUp .6s ease both}
      .torre-card{animation:aivaFadeUp .6s ease both;margin:10px 0;padding:14px 16px;border-radius:16px;
        background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14)}
      .sinal-barras{display:flex;gap:5px;align-items:flex-end;height:44px;margin:10px 0}
      .sinal-barras i{width:16px;border-radius:4px;background:linear-gradient(180deg,#22c55e,#0ea5e9);
        animation:aivaBarY 1s ease both;transform-origin:bottom}
      @keyframes aivaBarY{from{transform:scaleY(0)}to{transform:scaleY(1)}}
"""
s = s.replace("    </style>", css + "    </style>", 1)
s = s.replace(
  '<button class="scan-btn" id="btnScan3" type="button" aria-pressed="false">Scan de segurança</button>',
  '<button class="scan-btn" id="btnScan3" type="button" aria-pressed="false">Scan de segurança</button>\n'
  '        <button class="scan-btn" id="btnScan4" type="button" aria-pressed="false">Torres · rede móvel</button>', 1)

nivel = (d.get("sinal") or {}).get("nivel", 0)
barras = "".join(
    f'<i style="height:{10+i*9}px;opacity:{1 if i < nivel else .18};animation-delay:{i*0.12:.2f}s"></i>'
    for i in range(5))
celulas = ""
for i, c in enumerate(d["celulas"]):
    celulas += f"""
        <article class="torre-card" style="animation-delay:{i*0.07:.2f}s">
          <strong>Banda {html.escape(str(c["bandas"]))}</strong> · PCI {c["pci"]} · TAC {c["tac"]}<br>
          CI {c["ci"]} · eNodeB {c["enodeb"]} · setor {c["setor"]} · largura {c["largura_mhz"]} MHz
        </article>"""
alertas = ""
for i, a in enumerate(d["alertas"]):
    alertas += f"""
        <article class="achado {a["severidade"]}" style="animation-delay:{i*0.08:.2f}s">
          <span class="sev">{a["severidade"]}</span><h3>{html.escape(a["titulo"])}</h3>
          <p>{html.escape(a["recomendacao"])}</p></article>"""
sinal = d.get("sinal") or {}
secao = f"""
      <section id="scan4" aria-label="Scan de torres da rede móvel">
        <h2>Torres · rede móvel</h2>
        <p>Ferramenta criada no Termux (<code>python3 ~/scan_torres.py</code>), executada em {d["quando"]}:
        célula atual e vizinhas, banda, PCI/TAC/CI e qualidade do sinal, com alerta se cair para 2G.</p>
        <div class="torre-card">
          <strong>{html.escape(d["operadora"])} · {html.escape(d["tecnologia"])}</strong>
          <div class="sinal-barras">{barras}</div>
          <p>Sinal <strong>{html.escape(d["qualidade"])}</strong> — RSRP {sinal.get("rsrp")} dBm ·
          RSRQ {sinal.get("rsrq")} dB · SINR {sinal.get("sinr")} dB ·
          {len(d["celulas"])} célula(s) enxergadas</p>
        </div>
        {celulas}
        {alertas}
      </section>
"""
alvo = '      <section class="stats" aria-label="Resumo da varredura">'
s = s.replace(alvo, secao + alvo, 1)
s = s.replace("document.getElementById('btnScan3')]",
              "document.getElementById('btnScan3'),document.getElementById('btnScan4')]", 1)
s = s.replace("document.getElementById('scan3')]",
              "document.getElementById('scan3'),document.getElementById('scan4')]", 1)
p.write_text(s, encoding="utf-8")
print("TORRES_OK", len(d["celulas"]), "celulas", len(s), "bytes")
