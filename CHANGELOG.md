# Changelog

## 1.0.0 — 2026-12-14

- Lançamento do ARA 466 Grafia: auditor local de texto, codificação e
  Unicode em Python (biblioteca padrão apenas), porta 4660 só em
  127.0.0.1.
- Detecções: mojibake, NFD, invisíveis e controles, bidi (Trojan
  Source), homóglifos, BOM, bytes inválidos, CRLF/LF misturado,
  tabs × espaços, aspas tipográficas em código e emoji quebrado —
  sempre com arquivo:linha:coluna, codepoints nomeados e correção
  antes/depois.
- Interface de caixa de tipos móveis: gaveta compartimentada com
  filtro por tipo, componedor de latão, prova de revisão e pinça para
  auditar trecho colado. Offline, sem CDN nem fontes externas.
- CLI `demo`/`scan`/`serve`/`grafico`/`help`, API JSON com
  200/400/404/405, gráfico SVG gerado pelo próprio código e
  conferido byte a byte.
