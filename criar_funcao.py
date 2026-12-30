#!/usr/bin/env python3
"""Aplica na interface a funcao criada no Termux (testar_aparelho.py)
e a identificacao salva no celular. Rodar dentro de ~/varredura-wifi."""
import pathlib
p = pathlib.Path("index.html")
s = p.read_text(encoding="utf-8")

def trocar(velho, novo):
    global s
    assert velho in s, "nao achei: " + velho[:70]
    s = s.replace(velho, novo, 1)

# 1) comando do passo 2 passa a ser o script criado no Termux
trocar("var cmd = 'nmap -sV -p 22,53,80,443,554,5000,8001,8080 ' + d.ip;",
       "var cmd = 'python3 ~/testar_aparelho.py ' + d.ip;")
trocar("copyText('nmap -sV -p 22,53,80,443,554,5000,8001,8080 ' + d.ip, this, 'Comando copiado ✓');",
       "copyText('python3 ~/testar_aparelho.py ' + d.ip, this, 'Comando copiado ✓');")
trocar("'Cole no Termux: <code>' + cmd + '</code>. Porta <strong>554</strong> = câmera, ' +",
       "'Cole no Termux: <code>' + cmd + '</code> — o código foi criado no próprio Termux e já responde o tipo provável. Porta <strong>554</strong> = câmera, ' +")

# 2) identificacao fica salva no celular (localStorage)
trocar("      var selectedIp = '192.168.1.1';",
"""      /* identificações salvas neste celular */
      try {
        var salvos = JSON.parse(localStorage.getItem('aiva-identificados') || '{}');
        DEVICES.forEach(function(d){
          var sv = salvos[d.ip];
          if (!sv) return;
          var t = TYPES.filter(function(x){ return x.key === sv.type; })[0];
          if (!t) return;
          d._orig = { name:d.name, icon:d.icon, status:d.status, note:d.note };
          d.name = sv.name || t.label; d.icon = t.icon; d.status = 'ok';
          d.userIdentified = true;
          d.note = 'Identificado por você neste celular como ' + t.label.toLowerCase() + '.';
        });
      } catch(e) {}

      var selectedIp = '192.168.1.1';""")
trocar("          d.userIdentified = true;",
"""          d.userIdentified = true;
          try {
            var sv2 = JSON.parse(localStorage.getItem('aiva-identificados') || '{}');
            sv2[d.ip] = { type: type.key, name: given };
            localStorage.setItem('aiva-identificados', JSON.stringify(sv2));
          } catch(e) {}""")
trocar("          d.userIdentified = false;",
"""          d.userIdentified = false;
          try {
            var sv3 = JSON.parse(localStorage.getItem('aiva-identificados') || '{}');
            delete sv3[d.ip];
            localStorage.setItem('aiva-identificados', JSON.stringify(sv3));
          } catch(e) {}""")
trocar("d.note = 'Identificado por você nesta sessão como '",
       "d.note = 'Identificado por você neste celular como '")

p.write_text(s, encoding="utf-8")
print("FUNCAO_APLICADA_OK", len(s))
