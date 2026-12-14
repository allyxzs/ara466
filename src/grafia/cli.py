"""CLI do ARA 466 Grafia: demo / scan / serve / grafico / help."""

import json
import os
import sys

from .core import auditar_caminho, demo
from .grafico import grafico_svg
from .report import relatorio
from .server import HOST, PORTA, servir

AJUDA = """ARA 466 Grafia — Cada caractere, no seu lugar
Auditor local de texto, codificação e Unicode. Nada sai da sua máquina.

Uso:
  bin/ara466 demo [--json]            demonstração determinística embutida
  bin/ara466 scan <caminho> [--json]  audita arquivo ou pasta local
  bin/ara466 serve                    web em http://127.0.0.1:4660
  bin/ara466 grafico [destino.svg]    gera o gráfico SVG (padrão:
                                      assets/grafico.svg)
  bin/ara466 help                     esta ajuda (também --help)

Detecta mojibake, NFD, invisíveis, bidi (Trojan Source), homóglifos,
BOM, bytes inválidos, CRLF/LF misturado, tabs × espaços, aspas
tipográficas em código e emoji quebrado — sempre com
arquivo:linha:coluna, codepoints nomeados e correção antes/depois.
"""


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    comando = args[0] if args else "help"
    resto = args[1:]
    quer_json = "--json" in resto
    resto = [a for a in resto if a != "--json"]

    if comando in ("help", "--help", "-h"):
        print(AJUDA)
        return 0
    if comando == "demo":
        r = demo()
        print(json.dumps(r.para_dict(), ensure_ascii=False, indent=2)
              if quer_json else relatorio(r, "ARA 466 Grafia · demonstração"),
              end="" if not quer_json else "\n")
        return 0
    if comando == "scan":
        if not resto:
            print("uso: bin/ara466 scan <caminho> [--json]", file=sys.stderr)
            return 2
        try:
            r = auditar_caminho(resto[0])
        except FileNotFoundError:
            print("caminho não encontrado: %s" % resto[0], file=sys.stderr)
            return 2
        if quer_json:
            print(json.dumps(r.para_dict(), ensure_ascii=False, indent=2))
        else:
            print(relatorio(r), end="")
        return 0
    if comando == "serve":
        servir(HOST, PORTA)
        return 0
    if comando == "grafico":
        destino = resto[0] if resto else os.path.join("assets", "grafico.svg")
        pasta = os.path.dirname(destino)
        if pasta:
            os.makedirs(pasta, exist_ok=True)
        with open(destino, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(grafico_svg())
        print("gráfico escrito em %s" % destino)
        return 0
    print("comando desconhecido: %s\n\n%s" % (comando, AJUDA),
          file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
