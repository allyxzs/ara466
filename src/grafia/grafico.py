"""Gráfico SVG determinístico: achados da demo por tipo."""

from .core import ROTULOS, demo

_LARGURA = 820
_ALTURA = 460


def _esc(texto: str) -> str:
    return (texto.replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


def grafico_svg() -> str:
    r = demo()
    por_tipo = r.por_tipo()
    maximo = max(por_tipo.values()) if por_tipo else 1
    partes = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" '
        'viewBox="0 0 %d %d">' % (_LARGURA, _ALTURA, _LARGURA, _ALTURA),
        '<rect width="%d" height="%d" fill="#f3e9d2"/>' % (_LARGURA, _ALTURA),
        '<rect x="18" y="18" width="%d" height="%d" fill="none" '
        'stroke="#5b3a1e" stroke-width="3"/>'
        % (_LARGURA - 36, _ALTURA - 36),
        '<text x="48" y="66" font-family="Georgia, serif" font-size="30" '
        'fill="#2e1c0d">ARA 466 Grafia</text>',
        '<text x="48" y="94" font-family="Georgia, serif" font-size="16" '
        'fill="#6b4a26">Achados da demonstração por tipo — nota %d/100, '
        '%d achados em %d arquivos</text>'
        % (r.nota, len(r.achados), r.arquivos),
    ]
    y = 132
    for tipo, qtd in por_tipo.items():
        largura = int(430 * qtd / maximo)
        partes.append(
            '<text x="48" y="%d" font-family="monospace" font-size="14" '
            'fill="#2e1c0d">%s</text>' % (y + 15, _esc(tipo)))
        partes.append(
            '<rect x="250" y="%d" width="%d" height="18" fill="#8a5a2b" '
            'stroke="#5b3a1e"/>' % (y, largura))
        partes.append(
            '<text x="%d" y="%d" font-family="monospace" font-size="14" '
            'fill="#2e1c0d">%d</text>' % (258 + largura, y + 15, qtd))
        partes.append(
            '<text x="48" y="%d" font-family="Georgia, serif" '
            'font-size="11" fill="#6b4a26">%s</text>'
            % (y + 30, _esc(ROTULOS[tipo])))
        y += 34
    partes.append(
        '<text x="48" y="%d" font-family="Georgia, serif" font-size="13" '
        'fill="#6b4a26">Cada caractere, no seu lugar · 127.0.0.1:4660 · '
        '100%% local</text>' % (_ALTURA - 34))
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
