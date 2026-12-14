![ARA 466 Grafia em ação](assets/demo.gif)

# ARA 466 · Grafia

<img src="assets/logo.svg" alt="Logo do ARA 466 Grafia: tipo de chumbo G espelhado numa caixa de madeira" width="120" align="right">

**Cada caractere, no seu lugar.**

Auditor **local e privado** de texto, codificação e Unicode em código e
dados. Ele varre arquivos da sua máquina e aponta o que o olho não vê:
mojibake (`cafÃ©`), acento decomposto em NFD, caractere invisível,
controle bidirecional do tipo Trojan Source, homóglifo cirílico em
identificador, BOM inesperado, CRLF/LF misturado, tabs × espaços,
aspas tipográficas em código e emoji quebrado. Cada achado vem com
evidência `arquivo:linha:coluna`, codepoints nomeados e a correção
antes/depois.

Nada sai da máquina: sem rede, sem nuvem, e o material auditado nunca
é executado — só lido como texto. Python 3 com biblioteca padrão apenas
(`unicodedata` faz o trabalho pesado).

![Prova de revisão do Grafia](assets/print.png)

## Demonstração

```console
$ bin/ara466 demo
ARA 466 Grafia · demonstração — Cada caractere, no seu lugar
==========================================================
Arquivos auditados: 3   Linhas: 21
Achados: 14   Nota: 14/100   Risco: alto
Severidade: alto 3 · médio 7 · baixo 4 · info 0
...
  [ALTO] cardapio.py:5:1  Homóglifo em identificador
      Identificador 'pаgamento' mistura latino com U+0430 CYRILLIC
      SMALL LETTER A, que imita 'a'. Visualmente igual,
      semanticamente outro nome.
      correção: Antes: pаgamento → depois: pagamento (só letras latinas).
  [MEDIO] cardapio.py:2:12  Mojibake (UTF-8 lido como Latin-1)
      correção: Antes: Ã© → depois: é (recodifique a origem...)
  [ALTO] cardapio.py:7:21  Controle bidirecional (risco Trojan Source)
      codepoints: U+202E RIGHT-TO-LEFT OVERRIDE
```

A demo é determinística: 3 arquivos, 21 linhas, **14 achados**
(alto 3, médio 7, baixo 4), **nota 14/100**, risco alto. Os arquivos
problemáticos são gerados por escapes no código — nenhum byte ruim
mora no repositório. Para materializá-los e auditar de verdade:

```console
$ python3 exemplo/gerar_exemplo.py /tmp/exemplo-466
$ bin/ara466 scan /tmp/exemplo-466
```

## O que ele detecta

| Tipo | O que é | Severidade típica |
|---|---|---|
| `mojibake` | UTF-8 lido como Latin-1/Windows-1252 (`cafÃ©`, `â€™`) | médio |
| `nfd` | Acento combinante (NFD) onde o resto do projeto usa NFC | baixo |
| `invisivel` | Zero-width, soft hyphen, word joiner, controle cru | médio/alto |
| `bidi` | Overrides/isolates bidirecionais (Trojan Source, CVE-2021-42574) | alto |
| `homoglifo` | Cirílico/grego imitando latino em identificador | alto |
| `bom` | BOM UTF-8 ou UTF-16 no início do arquivo | baixo/médio |
| `codificacao` | Bytes que não formam UTF-8 válido (provável Latin-1) | alto |
| `crlf-misto` | CRLF e LF misturados, ou CR solto | médio |
| `tab-espaco` | Indentação com tabs e espaços no mesmo arquivo | baixo |
| `aspas-tipograficas` | `“ ” ‘ ’` em arquivo de código | médio |
| `emoji-quebrado` | ZWJ/VS-16/tom de pele órfão, bandeira sem par | baixo/médio |

Português acentuado correto em NFC **não** acusa nada, aspas
tipográficas em prosa (`.md`/`.txt`) são bem-vindas, e emoji composto
válido (família com ZWJ, coração com VS-16, bandeira em par) passa
limpo — tudo isso é coberto por testes de falso positivo.

## Como rodar

Requer Python 3.10+. Sem dependências para instalar.

```console
$ bin/ara466 demo                 # demonstração embutida
$ bin/ara466 demo --json          # idem, em JSON
$ bin/ara466 scan ./meu-projeto   # audita arquivo ou pasta local
$ bin/ara466 scan dados.csv --json
$ bin/ara466 serve                # web em http://127.0.0.1:4660
$ bin/ara466 grafico              # regenera assets/grafico.svg
$ bin/ara466 help                 # ajuda (também --help)
```

A varredura de pasta ignora `.git`, `node_modules`, `__pycache__`,
`target`, `build`, `dist` e ambientes virtuais, e só lê extensões de
texto conhecidas.

## Interface web

`bin/ara466 serve` sobe a página só em `127.0.0.1:4660`, sem CDN e
sem fontes externas — funciona offline. A interface é uma **caixa de
tipos móveis de tipografia antiga**: gaveta de madeira compartimentada
com tipos de chumbo espelhados (clique num compartimento para filtrar
por tipo de problema; passe o mouse para ver o codepoint), componedor
de latão segurando a linha sob revisão, prova impressa em papel
amarelado com carimbos de severidade e a pinça do tipógrafo para
auditar um trecho colado.

API JSON:

| Rota | Método | Resposta |
|---|---|---|
| `/` | GET | página da caixa de tipos |
| `/api/saude` | GET | `{"ok": true, ...}` |
| `/api/demo` | GET | resultado da demonstração |
| `/api/scan` | POST | `{"texto": "...", "nome": "x.py"}` ou `{"caminho": "/pasta/local"}` |

Erros seguem o padrão: `400` para JSON/caminho inválido, `404` para
rota desconhecida, `405` para método errado.

## Gráfico

![Achados da demonstração por tipo](assets/grafico.svg)

`assets/grafico.svg` é gerado pelo próprio código
(`bin/ara466 grafico`) e conferido byte a byte nos testes e no CI.

## Testes

```console
$ make test     # unittest: detecções, falsos positivos, API, gráfico
$ make demo
$ make serve
$ make grafico
```

## Estrutura

```
bin/ara466                  lançador executável
src/grafia/core.py          detecções, demo embutida, nota e risco
src/grafia/report.py        relatório em texto
src/grafia/grafico.py       gráfico SVG determinístico
src/grafia/web.py           página da caixa de tipos (offline)
src/grafia/server.py        servidor 127.0.0.1:4660 e API JSON
src/grafia/cli.py           demo / scan / serve / grafico / help
tests/test_grafia.py        testes (unittest)
exemplo/texto-correto.md    exemplo seguro que não acusa nada
exemplo/gerar_exemplo.py    gera os arquivos problemáticos por escapes
tools/make_assets.py        gera demo.gif e print.png via PIL
assets/                     logo, gráfico, GIF e print
```

## Limitações honestas

- Mojibake é heurística: sequências raras mas legítimas podem acusar,
  e mojibake já “consertado” pela metade pode escapar.
- Nem todo invisível é malícia: ZWJ/ZWNJ têm papel legítimo em vários
  idiomas e em emoji — por isso ZWJ entre emoji não acusa, e o
  relatório sempre mostra o contexto para você julgar.
- Homóglifo só é acusado quando o token mistura latino com
  cirílico/grego parecido; um identificador inteiro em outro alfabeto
  pode ser legítimo e não é acusado.
- A nota é um termômetro simples (pesos por severidade), não uma
  medida de segurança. O Grafia aponta e sugere; quem corrige é você.

## Licença

MIT © 2026 allyxzs. Veja [LICENSE](LICENSE).

---

Família ARA 4xx — ferramentas de dev locais e privadas: cada número é
um agente especialista que roda na sua máquina, sem mandar seu código
pra nuvem.
