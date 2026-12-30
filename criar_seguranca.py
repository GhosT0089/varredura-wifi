#!/usr/bin/env python3
"""Aplica o scan de seguranca (scan_seguranca.py, via Termux) na interface:
terceiro botao + tela animada com nota, achados e recomendacoes."""
import pathlib, json, html

p = pathlib.Path("index.html")
s = p.read_text(encoding="utf-8")
dados = json.load(open("/data/data/com.termux/files/home/scan_seguranca.json", encoding="utf-8"))
assert "btnScan3" not in s

css = """
      /* ---------- scan de seguranca (criado via Termux) ---------- */
      #scan3{display:none}
      #scan3.on{display:block;animation:aivaFadeUp .6s ease both}
      .score-wrap{display:flex;align-items:center;gap:18px;flex-wrap:wrap;margin:16px 0}
      .score-ring{width:128px;height:128px;border-radius:50%;display:grid;place-items:center;
        background:conic-gradient(#22c55e calc(var(--nota)*1%),rgba(255,255,255,.12) 0);
        animation:aivaPulse 2.8s ease-in-out infinite}
      .score-ring b{width:96px;height:96px;border-radius:50%;display:grid;place-items:center;
        background:#07111f;font-size:1.7rem}
      .achado{animation:aivaFadeUp .6s ease both;margin:10px 0;padding:14px 16px;border-radius:16px;
        background:rgba(255,255,255,.06);border-left:8px solid #38bdf8}
      .achado.critica{border-left-color:#ef4444}.achado.alta{border-left-color:#f97316}
      .achado.media{border-left-color:#eab308}.achado.baixa{border-left-color:#38bdf8}
      .achado.ok{border-left-color:#22c55e}
      .sev{display:inline-block;padding:2px 10px;border-radius:999px;font-size:.8rem;font-weight:800;
        text-transform:uppercase;background:rgba(255,255,255,.14)}
"""
s = s.replace("    </style>", css + "    </style>", 1)

s = s.replace(
  '<button class="scan-btn" id="btnScan2" type="button" aria-pressed="false">2ª varredura · redes ao redor</button>',
  '<button class="scan-btn" id="btnScan2" type="button" aria-pressed="false">2ª varredura · redes ao redor</button>\n'
  '        <button class="scan-btn" id="btnScan3" type="button" aria-pressed="false">Scan de segurança</button>', 1)

cartoes = ""
for i, a in enumerate(dados["achados"]):
    cartoes += f"""
        <article class="achado {a["severidade"]}" style="animation-delay:{i*0.08:.2f}s">
          <span class="sev">{a["severidade"]}</span>
          <h3>{html.escape(a["titulo"])}</h3>
          <p><strong>Onde:</strong> {html.escape(a["onde"])}</p>
          <p>{html.escape(a["recomendacao"])}</p>
        </article>"""

portas = dados.get("portas_abertas") or {}
portas_txt = ("; ".join(f'{ip}: {", ".join(map(str,ps))}' for ip, ps in portas.items())
              if portas else "nenhuma porta de risco respondeu nesta execução")

secao = f"""
      <section id="scan3" aria-label="Scan de segurança da rede">
        <h2>Scan de segurança</h2>
        <p>Ferramenta defensiva criada no Termux (<code>python3 ~/scan_seguranca.py</code>), executada em {dados["quando"]}:
        portas de risco nos aparelhos, cabeçalhos do painel do roteador e redes abertas ao redor.
        Ela não tenta senhas — só audita a sua própria rede.</p>
        <div class="score-wrap">
          <div class="score-ring" style="--nota:{dados["nota"]}"><b>{dados["nota"]}/100</b></div>
          <div><h3>Nota de segurança</h3>
          <p>Portas de risco abertas: {html.escape(portas_txt)}.</p>
          <p>Obs.: nesta execução o celular estava fora do Wi-Fi de casa, então os aparelhos
          da rede local não responderam; conecte no Wi-Fi e rode o comando de novo para auditar todos.</p></div>
        </div>
        {cartoes}
      </section>
"""
alvo = '      <section class="stats" aria-label="Resumo da varredura">'
s = s.replace(alvo, secao + alvo, 1)

velho_js = """        var b1=document.getElementById('btnScan1'), b2=document.getElementById('btnScan2'),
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
        b2.addEventListener('click',function(){mostrar(true)});"""
novo_js = """        var botoes=[document.getElementById('btnScan1'),document.getElementById('btnScan2'),document.getElementById('btnScan3')];
        var telas=[null,document.getElementById('scan2'),document.getElementById('scan3')];
        var principais=document.querySelectorAll('.stats,.radar-panel,.detail,.list-head,.grid,.empty,.cols,footer');
        function mostrar(qual){
          botoes.forEach(function(b,i){ b.setAttribute('aria-pressed', String(i===qual)); });
          telas.forEach(function(t,i){ if(t) t.classList.toggle('on', i===qual); });
          principais.forEach(function(el){ el.style.display = qual===0 ? '' : 'none'; });
          if (navigator.vibrate) navigator.vibrate(25);
          window.scrollTo({top:0,behavior:'smooth'});
        }
        botoes.forEach(function(b,i){ b.addEventListener('click',function(){mostrar(i)}); });"""
assert velho_js in s
s = s.replace(velho_js, novo_js, 1)
p.write_text(s, encoding="utf-8")
print("SEGURANCA_OK", dados["nota"], len(dados["achados"]), "achados", len(s), "bytes")
