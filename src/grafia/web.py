"""Página única do ARA 466 Grafia: caixa de tipos móveis.

Sem CDN, sem fontes externas: madeira, chumbo e papel só com CSS/SVG
desenhados à mão e fontes do sistema. Funciona 100% offline.
"""

from .core import ROTULOS

# Glifo espelhado de cada compartimento (tipo de chumbo).
GLIFOS = {
    "mojibake": "Ã©", "nfd": "a\u0301", "invisivel": "␣", "bidi": "⇄",
    "homoglifo": "а", "bom": "§", "codificacao": "�",
    "crlf-misto": "¶", "tab-espaco": "⇥",
    "aspas-tipograficas": "“”", "emoji-quebrado": "☺",
}


def pagina() -> str:
    compartimentos = "\n".join(
        '<button class="casa" data-tipo="%s" title="%s">'
        '<span class="tipo">%s</span><span class="rotulo">%s</span>'
        '<span class="conta" id="conta-%s">0</span></button>'
        % (tipo, ROTULOS[tipo], GLIFOS[tipo], tipo, tipo)
        for tipo in ROTULOS)
    return """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 466 Grafia — Cada caractere, no seu lugar</title>
<style>
  * { box-sizing: border-box; }
  body { margin:0; font-family: Georgia, 'Times New Roman', serif;
    background:
      repeating-linear-gradient(90deg,#4a2f18 0 46px,#53351c 46px 92px),
      #4a2f18; color:#2e1c0d; }
  header { text-align:center; padding:26px 16px 6px; color:#f3e9d2; }
  header h1 { margin:0; font-size:40px; letter-spacing:6px;
    text-shadow:0 2px 0 #2a1a0b; }
  header p { margin:4px 0 0; font-style:italic; color:#d9c39a; }
  .placa { display:inline-block; margin-top:10px; padding:3px 14px;
    border:2px solid #c9a45c; color:#e8d5a8; letter-spacing:2px;
    font-size:13px; background:#3a2412; }
  main { max-width:1060px; margin:18px auto 40px; padding:0 14px; }
  .gaveta { background:linear-gradient(#7a5230,#66421f);
    border:6px solid #3a2412; box-shadow:inset 0 0 0 3px #8a6238,
    0 14px 30px rgba(0,0,0,.55); padding:14px; }
  .gaveta h2 { margin:0 0 10px; color:#f3e9d2; font-size:17px;
    letter-spacing:3px; font-variant:small-caps; }
  .casas { display:grid; grid-template-columns:repeat(auto-fill,minmax(150px,1fr));
    gap:8px; }
  .casa { position:relative; text-align:left; cursor:pointer;
    background:linear-gradient(#5d3d20,#4c3018);
    border:3px solid #2e1c0d; box-shadow:inset 0 3px 8px rgba(0,0,0,.7);
    color:#e8d5a8; padding:10px 10px 8px; font-family:inherit; }
  .casa:hover, .casa.ativa { background:linear-gradient(#7d5836,#66421f);
    outline:2px solid #c9a45c; }
  .casa .tipo { display:block; font-size:30px; line-height:1.1;
    transform:scaleX(-1); color:#cfd2d6;
    text-shadow:1px 1px 0 #222, -1px -1px 0 #8f959c; }
  .casa .rotulo { display:block; font-size:12px; letter-spacing:1px;
    margin-top:5px; }
  .casa .conta { position:absolute; top:8px; right:8px; min-width:24px;
    text-align:center; background:#f3e9d2; color:#5b1a1a; font-weight:bold;
    border:1px solid #8a6238; padding:1px 5px; }
  .componedor { margin:18px 0 0; background:linear-gradient(#b08d4f,#8a6a35);
    border:3px solid #5e471c; padding:10px 14px; color:#2e1c0d;
    box-shadow:0 4px 10px rgba(0,0,0,.4); }
  .componedor .linha { font-family:'Courier New', monospace; font-size:17px;
    background:#f7efdb; border:1px inset #8a6a35; padding:7px 10px;
    white-space:pre-wrap; word-break:break-all; }
  .componedor small { letter-spacing:2px; font-variant:small-caps; }
  .prova { margin-top:18px; background:
      repeating-linear-gradient(#f7efdb 0 27px,#efe2c4 27px 28px);
    border:1px solid #c9b183; box-shadow:0 10px 24px rgba(0,0,0,.5);
    padding:20px 26px 26px 54px; position:relative; }
  .prova:before { content:""; position:absolute; left:38px; top:0; bottom:0;
    border-left:2px solid #c08552; }
  .prova h2 { margin:0 0 4px; font-variant:small-caps; letter-spacing:2px; }
  .resumo { font-style:italic; color:#6b4a26; margin-bottom:14px; }
  .achado { border-bottom:1px dashed #c9b183; padding:9px 0; }
  .achado .onde { font-family:'Courier New', monospace; font-size:14px; }
  .selo { display:inline-block; transform:rotate(-3deg); border:2px solid;
    padding:0 7px; font-size:11px; letter-spacing:2px; margin-right:8px;
    font-variant:small-caps; background:rgba(255,255,255,.35); }
  .selo.alto { color:#8c1d18; border-color:#8c1d18; }
  .selo.medio { color:#9a5b12; border-color:#9a5b12; }
  .selo.baixo, .selo.info { color:#43603a; border-color:#43603a; }
  .achado .trecho { font-family:'Courier New', monospace; background:#fff8e6;
    padding:2px 6px; }
  .achado .correcao { color:#5b1a1a; }
  .achado .codepoints { font-size:12px; color:#6b4a26;
    font-family:'Courier New', monospace; }
  .pinca { margin-top:18px; background:#f7efdb; border:1px solid #c9b183;
    padding:16px 20px; }
  .pinca textarea { width:100%; min-height:84px; font-family:'Courier New',
    monospace; font-size:15px; background:#fffdf4; border:1px inset #c9b183;
    padding:8px; }
  .pinca button { margin-top:10px; font-family:inherit; font-size:16px;
    letter-spacing:1px; background:#5b3a1e; color:#f3e9d2; border:2px solid
    #2e1c0d; padding:8px 22px; cursor:pointer; }
  .pinca button:hover { background:#7a5230; }
  #ficha { position:fixed; right:16px; bottom:16px; max-width:340px;
    background:#2e1c0d; color:#f3e9d2; border:2px solid #c9a45c;
    padding:10px 14px; font-family:'Courier New', monospace; font-size:13px;
    display:none; box-shadow:0 8px 20px rgba(0,0,0,.6); }
  footer { text-align:center; color:#d9c39a; padding:0 16px 30px;
    font-style:italic; }
</style>
</head>
<body>
<header>
  <h1>GRAFIA</h1>
  <p>ARA 466 · auditor local de texto, codificação e Unicode</p>
  <span class="placa">CADA CARACTERE, NO SEU LUGAR · 127.0.0.1:4660</span>
</header>
<main>
  <section class="gaveta" aria-label="Caixa de tipos">
    <h2>Caixa de tipos — clique num compartimento para filtrar</h2>
    <div class="casas">
__COMPARTIMENTOS__
    </div>
  </section>

  <section class="componedor" aria-label="Componedor">
    <small>Componedor de latão — linha sob a pinça</small>
    <div class="linha" id="linha-composta">—</div>
  </section>

  <section class="prova" aria-label="Prova impressa">
    <h2>Prova de revisão</h2>
    <div class="resumo" id="resumo">Compondo a prova…</div>
    <div id="achados"></div>
  </section>

  <section class="pinca" aria-label="Auditar trecho">
    <h2 style="margin-top:0;font-variant:small-caps;letter-spacing:2px">
      Pinça do tipógrafo — audite um trecho</h2>
    <textarea id="trecho" placeholder="Cole aqui o texto suspeito…"></textarea>
    <br><button id="auditar">Compor e revisar</button>
    <button id="demo">Voltar à demonstração</button>
  </section>
</main>
<div id="ficha" role="status"></div>
<footer>Nada sai desta máquina: a revisão é feita localmente, sem rede.</footer>
<script>
let dados = null, filtro = null;
const ficha = document.getElementById('ficha');
function esc(s){return s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;',
  '>':'&gt;','"':'&quot;'}[c]));}
function render(){
  const r = dados;
  document.getElementById('resumo').textContent =
    r.arquivos + ' arquivo(s) · ' + r.linhas + ' linhas · ' +
    r.total_achados + ' achados · nota ' + r.nota + '/100 · risco ' + r.risco +
    (filtro ? ' · filtrando: ' + filtro : '');
  for (const tipo in r.por_tipo) {
    const el = document.getElementById('conta-' + tipo);
    if (el) el.textContent = r.por_tipo[tipo];
  }
  document.querySelectorAll('.casa').forEach(c => {
    const tipo = c.dataset.tipo;
    if (!(tipo in r.por_tipo))
      document.getElementById('conta-' + tipo).textContent = '0';
    c.classList.toggle('ativa', filtro === tipo);
  });
  const lista = r.achados.filter(a => !filtro || a.tipo === filtro);
  document.getElementById('achados').innerHTML = lista.length
    ? lista.map(a =>
      '<article class="achado" data-trecho="' + esc(a.trecho) + '">' +
      '<span class="selo ' + a.severidade + '">' + a.severidade + '</span>' +
      '<span class="onde">' + esc(a.arquivo) + ':' + a.linha + ':' +
      a.coluna + '</span> <strong>' + esc(a.rotulo) + '</strong><br>' +
      '<span class="trecho">' + esc(a.trecho) + '</span><br>' +
      esc(a.detalhe) + '<br><span class="correcao">✎ ' +
      esc(a.sugestao) + '</span><br><span class="codepoints">' +
      esc(a.codepoints.join(' · ')) + '</span></article>').join('')
    : '<p>Nenhum achado neste compartimento. Tipo limpo, gaveta em ordem.</p>';
  document.querySelectorAll('.achado').forEach(el => {
    el.addEventListener('mouseenter', () => {
      document.getElementById('linha-composta').textContent =
        el.dataset.trecho;
    });
  });
  if (lista.length)
    document.getElementById('linha-composta').textContent = lista[0].trecho;
}
async function carregar(url, opcoes){
  const resp = await fetch(url, opcoes);
  dados = await resp.json();
  render();
}
document.querySelectorAll('.casa').forEach(c => {
  c.addEventListener('click', () => {
    filtro = (filtro === c.dataset.tipo) ? null : c.dataset.tipo;
    render();
  });
  c.addEventListener('mouseenter', () => {
    const glifo = c.querySelector('.tipo').textContent;
    const cps = [...glifo].map(ch =>
      'U+' + ch.codePointAt(0).toString(16).toUpperCase().padStart(4,'0')
    ).join(' ');
    ficha.textContent = c.title + ' — tipo espelhado: ' + cps;
    ficha.style.display = 'block';
  });
  c.addEventListener('mouseleave', () => ficha.style.display = 'none');
});
document.getElementById('auditar').addEventListener('click', () => {
  carregar('/api/scan', {method:'POST',
    headers:{'Content-Type':'application/json'},
    body: JSON.stringify({texto: document.getElementById('trecho').value,
      nome: 'trecho.txt'})});
});
document.getElementById('demo').addEventListener('click', () =>
  carregar('/api/demo'));
carregar('/api/demo');
</script>
</body>
</html>
""".replace("__COMPARTIMENTOS__", compartimentos)
