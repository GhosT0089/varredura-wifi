#!/usr/bin/env python3
"""Adiciona 'telefones nesta torre': so o proprio aparelho e visivel."""
import pathlib
p = pathlib.Path("index.html"); s = p.read_text(encoding="utf-8")
assert "telefones-torre" not in s
card = """
        <article class="torre-card" id="telefones-torre">
          <h3>Telefones nesta torre</h3>
          <p><strong>GHOST · moto g35 5G (Android 15)</strong> — o seu, conectado agora:
          Claro BRA LTE, banda 1, PCI 484, TAC 40134, CI 87141149.</p>
          <p>Os outros telefones conectados na mesma torre <strong>não aparecem</strong>:
          a torre não divulga essa lista para nenhum aparelho — só a operadora sabe.
          Nenhum scan, app ou ferramenta consegue listar os telefones dos outros;
          o que dá para ver é só a sua conexão e as células vizinhas, como acima.</p>
        </article>
"""
alvo = '        <article class="achado ok"'
assert alvo in s
s = s.replace(alvo, card + alvo, 1)
p.write_text(s, encoding="utf-8")
print("TELEFONES_OK", len(s), "bytes")
