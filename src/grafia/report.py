"""Relatório em texto do ARA 466 Grafia."""

from .core import ROTULOS, Resultado


def relatorio(r: Resultado, titulo: str = "ARA 466 Grafia") -> str:
    linhas = [
        titulo + " — Cada caractere, no seu lugar",
        "=" * 58,
        "Arquivos auditados: %d   Linhas: %d" % (r.arquivos, r.linhas),
        "Achados: %d   Nota: %d/100   Risco: %s"
        % (len(r.achados), r.nota, r.risco),
    ]
    sev = r.por_severidade()
    linhas.append("Severidade: alto %d · médio %d · baixo %d · info %d"
                  % (sev["alto"], sev["medio"], sev["baixo"], sev["info"]))
    if r.achados:
        linhas.append("")
        linhas.append("Por tipo:")
        for tipo, qtd in r.por_tipo().items():
            linhas.append("  %-22s %d  %s" % (tipo, qtd, ROTULOS[tipo]))
        linhas.append("")
        linhas.append("Evidências (arquivo:linha:coluna):")
        for a in r.achados:
            d = a.para_dict()
            linhas.append("  [%s] %s:%d:%d  %s"
                          % (a.severidade.upper(), a.arquivo, a.linha,
                             a.coluna, ROTULOS[a.tipo]))
            linhas.append("      trecho: %s" % d["trecho"])
            linhas.append("      %s" % a.detalhe)
            linhas.append("      correção: %s" % a.sugestao)
            if a.codepoints:
                linhas.append("      codepoints: %s"
                              % "; ".join(a.codepoints))
    else:
        linhas.append("")
        linhas.append("Nenhum problema de grafia encontrado. "
                      "A caixa de tipos está em ordem.")
    return "\n".join(linhas) + "\n"
