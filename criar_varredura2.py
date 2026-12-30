#!/usr/bin/env python3
"""Adiciona a segunda varredura (redes ao redor) + animacoes na interface.
Dados vem de ~/varredura2.json, gerado no Termux por varredura2_redes.py."""
import pathlib, json, html, math

p = pathlib.Path("index.html")
s = p.read_text(encoding="utf-8")
dados = json.load(open("/data/data/com.termux/files/home/varredura2.json", encoding="utf-8"))
redes = dados["redes"]
quando = dados["quando"]

css = """
      /* ---------- animacoes + segunda varredura (criado via Termux) ---------- */
      @keyframes aivaFadeUp{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:none}}
      @keyframes aivaPulse{0%,100%{transform:scale(1)}50%{transform:scale(1.12)}}
      @keyframes aivaSweep{from{transform:rotate(0)}to{transform:rotate(360deg)}}
      @keyframes aivaBar{from{width:0}}
      @keyframes aivaGlow{0%,100%{filter:brightness(1)}50%{filter:brightness(1.35)}}
      .wrap>*{animation:aivaFadeUp .7s ease both}
      .wrap>*:nth-child(2){animation-delay:.08s}.wrap>*:nth-child(3){animation-delay:.16s}
      .wrap>*:nth-child(4){animation-delay:.24s}.wrap>*:nth-child(5){animation-delay:.32s}
      .node{animation:aivaPulse 2.6s ease-in-out infinite}
      .scan-toggle{display:flex;gap:10px;margin:18px 0;flex-wrap:wrap}
      .scan-btn{flex:1 1 160px;min-height:56px;border-radius:16px;border:2px solid rgba(255,255,255,.25);
        background:rgba(255,255,255,.06);color:inherit;font-size:1.05rem;font-weight:700;cursor:pointer;
        transition:transform .25s ease,background .25s ease,border-color .25s ease}
      .scan-btn:active{transform:scale(.97)}
      .scan-btn[aria-pressed="true"]{background:linear-gradient(135deg,#0ea5e9,#22c55e);border-color:transparent;color:#04121f;
        animation:aivaGlow 2.4s ease-in-out infinite}
      #scan2{display:none}
      #scan2.on{display:block;animation:aivaFadeUp .6s ease both}
      .scan2-radar{position:relative;width:min(88vw,420px);aspect-ratio:1;margin:14px auto;border-radius:50%;
        border:2px solid rgba(56,189,248,.45);overflow:hidden;
        background:radial-gradient(circle,rgba(14,165,233,.14) 0 33%,transparent 33% 66%,rgba(14,165,233,.08) 66%)}
      .scan2-sweep{position:absolute;inset:0;border-radius:50%;
        background:conic-gradient(from 0deg,rgba(34,197,94,.55),transparent 70deg);
        animation:aivaSweep 4s linear infinite}
      .scan2-dot{position:absolute;width:14px;height:14px;margin:-7px;border-radius:50%;
        background:#38bdf8;box-shadow:0 0 14px #38bdf8;animation:aivaPulse 1.8s ease-in-out infinite}
      .scan2-dot.forte{background:#22c55e;box-shadow:0 0 16px #22c55e}
      .scan2-center{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);font-weight:800;
        background:rgba(2,12,24,.75);padding:6px 12px;border-radius:999px}
      .rede-card{animation:aivaFadeUp .6s ease both;margin:10px 0;padding:14px 16px;border-radius:16px;
        background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14)}
      .rede-top{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap}
      .rede-bar{height:12px;border-radius:999px;background:rgba(255,255,255,.12);margin-top:10px;overflow:hidden}
      .rede-fill{height:100%;border-radius:999px;background:linear-gradient(90deg,#0ea5e9,#22c55e);
        animation:aivaBar 1.2s ease both}
      @media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
"""
assert "aivaFadeUp" not in s
s = s.replace("    </style>", css + "    </style>", 1)

botoes = """
      <div class="scan-toggle" role="group" aria-label="Selecionar varredura">
        <button class="scan-btn" id="btnScan1" type="button" aria-pressed="true">1ª varredura · aparelhos</button>
        <button class="scan-btn" id="btnScan2" type="button" aria-pressed="false">2ª varredura · redes ao redor</button>
      </div>
"""
alvo = '      <section class="stats" aria-label="Resumo da varredura">'
assert alvo in s
s = s.replace(alvo, botoes + alvo, 1)

pontos = ""
cartoes = ""
for i, r in enumerate(redes):
    ang = math.radians(i * 137.5)
    raio = 12 + (100 - r["forca"]) * 0.34
    x = 50 + raio * math.cos(ang)
    y = 50 + raio * math.sin(ang)
    classe = " forte" if r["rssi"] >= -65 else ""
    pontos += (f'<span class="scan2-dot{classe}" style="left:{x:.1f}%;top:{y:.1f}%;'
               f'animation-delay:{i*0.13:.2f}s" title="{html.escape(r["ssid"])}"></span>')
    cartoes += f"""
        <article class="rede-card" style="animation-delay:{i*0.07:.2f}s">
          <div class="rede-top"><strong>{html.escape(r["ssid"])}</strong>
          <span>{r["rssi"]} dBm · {r["banda"]} · canal {r["canal"]} · {r["seguranca"]}</span></div>
          <div class="rede-bar"><div class="rede-fill" style="width:{r["forca"]}%"></div></div>
        </article>"""

secao = f"""
      <section id="scan2" aria-label="Segunda varredura: redes Wi-Fi ao redor">
        <h2>2ª varredura · redes Wi-Fi ao redor</h2>
        <p>Outro tipo de varredura, feita via Termux em {quando}: em vez dos aparelhos da sua rede,
        ela escuta as <strong>{len(redes)} redes</strong> que o celular enxerga ao redor, com banda, canal e força do sinal.
        Quanto mais perto do centro do radar, mais forte a rede.</p>
        <div class="scan2-radar"><div class="scan2-sweep"></div>{pontos}
          <span class="scan2-center">você</span></div>
        {cartoes}
      </section>
"""
s = s.replace(alvo, secao + alvo, 1)

js = """
    <script>
      /* botao para selecionar a segunda varredura (criado via Termux) */
      (function(){
        var b1=document.getElementById('btnScan1'), b2=document.getElementById('btnScan2'),
            s2=document.getElementById('scan2');
        var principais=document.querySelectorAll('.stats,.radar-panel,.detail,.list-head,.grid,.empty,.cols,footer');
        function mostrar(segunda){
          b1.setAttribute('aria-pressed', String(!segunda));
          b2.setAttribute('aria-pressed', String(segunda));
          s2.classList.toggle('on', segunda);
          principais.forEach(function(el){ el.style.display = segunda ? 'none' : ''; });
          if (navigator.vibrate) navigator.vibrate(25);
          window.scrollTo({top:0,behavior:'smooth'});
        }
        b1.addEventListener('click',function(){mostrar(false)});
        b2.addEventListener('click',function(){mostrar(true)});
      })();
    </script>
  </body>"""
s = s.replace("  </body>", js, 1)
p.write_text(s, encoding="utf-8")
print("VARREDURA2_OK", len(redes), "redes", len(s), "bytes")
