#!/usr/bin/env python3
"""Gera os arquivos problemáticos do exemplo a partir de escapes.

Os bytes ruins NÃO moram no repositório: são escritos sob demanda na
pasta indicada, para a demonstração não corromper clones nem editores.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "src"))
from grafia.core import arquivos_demo


def main() -> int:
    destino = sys.argv[1] if len(sys.argv) > 1 else "exemplo-gerado"
    os.makedirs(destino, exist_ok=True)
    for nome, dados in arquivos_demo().items():
        with open(os.path.join(destino, nome), "wb") as fh:
            fh.write(dados)
        print("escrito", os.path.join(destino, nome))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
