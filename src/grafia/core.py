"""Núcleo do ARA 466 Grafia — auditor local de texto, codificação e Unicode.

Só lê arquivos locais. Nunca executa o material auditado e nunca acessa a
rede. Todas as detecções são heurísticas textuais com evidência
arquivo:linha:coluna e codepoints nomeados via unicodedata.
"""

from __future__ import annotations

import os
import re
import unicodedata
from dataclasses import dataclass, field

# ---------------------------------------------------------------- constantes

SEVERIDADES = ("alto", "medio", "baixo", "info")
PESO = {"alto": 12, "medio": 6, "baixo": 2, "info": 1}

ROTULOS = {
    "mojibake": "Mojibake (UTF-8 lido como Latin-1)",
    "nfd": "Acento decomposto (NFD)",
    "invisivel": "Caractere invisível ou de controle",
    "bidi": "Controle bidirecional (risco Trojan Source)",
    "homoglifo": "Homóglifo em identificador",
    "bom": "BOM inesperado",
    "codificacao": "Bytes inválidos em UTF-8",
    "crlf-misto": "CRLF/LF misturado",
    "tab-espaco": "Tabs e espaços inconsistentes",
    "aspas-tipograficas": "Aspas tipográficas em código",
    "emoji-quebrado": "Emoji quebrado (ZWJ/VS órfão)",
}

EXTENSOES_TEXTO = {
    ".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".rs", ".java", ".c", ".h",
    ".cpp", ".cs", ".rb", ".php", ".sh", ".json", ".yaml", ".yml", ".toml",
    ".ini", ".cfg", ".csv", ".tsv", ".md", ".txt", ".html", ".css", ".sql",
    ".xml", ".env",
}
EXTENSOES_CODIGO = {
    ".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".rs", ".java", ".c", ".h",
    ".cpp", ".cs", ".rb", ".php", ".sh", ".json", ".yaml", ".yml", ".toml",
    ".sql", ".css",
}
IGNORAR_DIRS = {".git", "__pycache__", "node_modules", "target", "build",
                "dist", ".venv", "venv"}

# Invisíveis que quase nunca têm papel legítimo em código/dados.
INVISIVEIS = {
    "\u200b": "ZERO WIDTH SPACE",
    "\u2060": "WORD JOINER",
    "\u00ad": "SOFT HYPHEN",
    "\u180e": "MONGOLIAN VOWEL SEPARATOR",
    "\ufeff": "ZERO WIDTH NO-BREAK SPACE (BOM no meio do texto)",
}
BIDI = {
    "\u202a": "LEFT-TO-RIGHT EMBEDDING",
    "\u202b": "RIGHT-TO-LEFT EMBEDDING",
    "\u202c": "POP DIRECTIONAL FORMATTING",
    "\u202d": "LEFT-TO-RIGHT OVERRIDE",
    "\u202e": "RIGHT-TO-LEFT OVERRIDE",
    "\u2066": "LEFT-TO-RIGHT ISOLATE",
    "\u2067": "RIGHT-TO-LEFT ISOLATE",
    "\u2068": "FIRST STRONG ISOLATE",
    "\u2069": "POP DIRECTIONAL ISOLATE",
}
# Cirílicos/gregos que imitam letras latinas.
HOMOGLIFOS = {
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
    "\u0441": "c", "\u0445": "x", "\u0443": "y", "\u0456": "i",
    "\u0458": "j", "\u04bb": "h", "\u0410": "A", "\u0412": "B",
    "\u0415": "E", "\u041a": "K", "\u041c": "M", "\u041d": "H",
    "\u041e": "O", "\u0420": "P", "\u0421": "C", "\u0422": "T",
    "\u0425": "X", "\u03bf": "o", "\u03b1": "a", "\u03bd": "v",
    "\u03c1": "p", "\u03c4": "t", "\u0391": "A", "\u0392": "B",
    "\u0395": "E", "\u0397": "H", "\u0399": "I", "\u039a": "K",
    "\u039c": "M", "\u039d": "N", "\u039f": "O", "\u03a1": "P",
    "\u03a4": "T", "\u03a7": "X", "\u0396": "Z",
}
ASPAS = {"\u201c": '"', "\u201d": '"', "\u2018": "'", "\u2019": "'",
         "\u00ab": '"', "\u00bb": '"'}

# Sequências típicas de mojibake: Ã/Â seguidos de sinal, â€… etc.
_RE_MOJIBAKE = re.compile(
    r"(?:\u00c3[\u0080-\u00bf\u2013\u2014\u2018\u2019\u201c\u201d]"
    r"|\u00c2[\u0080-\u00bf\u00a0-\u00bf]"
    r"|\u00e2\u20ac[\u2018\u2019\u201c\u201d\u2013\u2014\u00a6\u0153]"
    r"|\u00f0\u0178[\u0080-\u00bf])"
)
_RE_IDENT = re.compile(r"[^\W\d_][\w]*", re.UNICODE)


def nome_codepoint(ch: str) -> str:
    return "U+%04X %s" % (ord(ch), unicodedata.name(ch, "SEM NOME"))


def _visivel(texto: str) -> str:
    """Representa invisíveis de forma legível no relatório."""
    saida = []
    for ch in texto:
        if ch in INVISIVEIS or ch in BIDI or unicodedata.category(ch) in ("Cc", "Cf"):
            saida.append("<U+%04X>" % ord(ch))
        else:
            saida.append(ch)
    return "".join(saida)


@dataclass
class Achado:
    tipo: str
    severidade: str
    arquivo: str
    linha: int
    coluna: int
    trecho: str
    detalhe: str
    sugestao: str
    codepoints: list = field(default_factory=list)

    def para_dict(self) -> dict:
        return {
            "tipo": self.tipo,
            "rotulo": ROTULOS.get(self.tipo, self.tipo),
            "severidade": self.severidade,
            "arquivo": self.arquivo,
            "linha": self.linha,
            "coluna": self.coluna,
            "trecho": _visivel(self.trecho),
            "detalhe": self.detalhe,
            "sugestao": self.sugestao,
            "codepoints": self.codepoints,
        }


@dataclass
class Resultado:
    arquivos: int = 0
    linhas: int = 0
    achados: list = field(default_factory=list)

    @property
    def nota(self) -> int:
        return max(0, 100 - sum(PESO[a.severidade] for a in self.achados))

    @property
    def risco(self) -> str:
        if any(a.severidade == "alto" for a in self.achados):
            return "alto"
        if any(a.severidade == "medio" for a in self.achados):
            return "médio"
        if self.achados:
            return "baixo"
        return "nenhum"

    def por_tipo(self) -> dict:
        cont: dict = {}
        for a in self.achados:
            cont[a.tipo] = cont.get(a.tipo, 0) + 1
        return dict(sorted(cont.items()))

    def por_severidade(self) -> dict:
        cont = {s: 0 for s in SEVERIDADES}
        for a in self.achados:
            cont[a.severidade] += 1
        return cont

    def para_dict(self) -> dict:
        return {
            "arquivos": self.arquivos,
            "linhas": self.linhas,
            "nota": self.nota,
            "risco": self.risco,
            "total_achados": len(self.achados),
            "por_tipo": self.por_tipo(),
            "por_severidade": self.por_severidade(),
            "achados": [a.para_dict() for a in self.achados],
        }


# ------------------------------------------------------------------ detecções

def _pos(texto: str, indice: int):
    linha = texto.count("\n", 0, indice) + 1
    inicio = texto.rfind("\n", 0, indice)
    return linha, indice - inicio


def _trecho_linha(texto: str, indice: int) -> str:
    inicio = texto.rfind("\n", 0, indice) + 1
    fim = texto.find("\n", indice)
    if fim == -1:
        fim = len(texto)
    return texto[inicio:fim].rstrip("\r").strip()[:90]


def _conserta_mojibake(trecho: str) -> str:
    try:
        return trecho.encode("cp1252").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        try:
            return trecho.encode("latin-1").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            return trecho


def _eh_emoji(ch: str) -> bool:
    return ord(ch) >= 0x1F000 or unicodedata.category(ch) == "So"


def auditar_bytes(nome: str, dados: bytes) -> tuple:
    """Audita um arquivo a partir dos bytes crus. Retorna (achados, linhas)."""
    achados: list = []
    ext = os.path.splitext(nome)[1].lower()

    # BOM / codificação declarada pelos bytes.
    if dados.startswith(b"\xff\xfe") or dados.startswith(b"\xfe\xff"):
        achados.append(Achado(
            "bom", "medio", nome, 1, 1, "<BOM UTF-16>",
            "Arquivo começa com BOM de UTF-16; a maioria das ferramentas "
            "de código espera UTF-8 sem BOM.",
            "Converta o arquivo para UTF-8 sem BOM.",
            ["U+FEFF BYTE ORDER MARK"]))
        texto = dados.decode("utf-16", errors="replace")
    elif dados.startswith(b"\xef\xbb\xbf"):
        achados.append(Achado(
            "bom", "baixo", nome, 1, 1, "<BOM UTF-8>",
            "BOM UTF-8 no início; pode quebrar parsers e shebangs.",
            "Remova o BOM e salve como UTF-8 puro.",
            ["U+FEFF BYTE ORDER MARK"]))
        texto = dados[3:].decode("utf-8", errors="surrogateescape")
    else:
        texto = dados.decode("utf-8", errors="surrogateescape")

    # Bytes inválidos viram surrogates DC80–DCFF com surrogateescape.
    for i, ch in enumerate(texto):
        if 0xDC80 <= ord(ch) <= 0xDCFF:
            linha, coluna = _pos(texto, i)
            achados.append(Achado(
                "codificacao", "alto", nome, linha, coluna,
                _trecho_linha(texto, i),
                "Byte 0x%02X não forma UTF-8 válido aqui; o arquivo pode "
                "estar em Latin-1/Windows-1252." % (ord(ch) - 0xDC00),
                "Recodifique o arquivo para UTF-8 (ex.: iconv -f "
                "WINDOWS-1252 -t UTF-8).",
                ["byte 0x%02X" % (ord(ch) - 0xDC00)]))

    # Finais de linha.
    crlf = dados.count(b"\r\n")
    lf_solto = dados.count(b"\n") - crlf
    cr_solto = dados.count(b"\r") - crlf
    if crlf and lf_solto:
        achados.append(Achado(
            "crlf-misto", "medio", nome, 1, 1,
            "%d CRLF × %d LF" % (crlf, lf_solto),
            "O arquivo mistura finais CRLF e LF; diffs ficam ruidosos e "
            "scripts podem falhar.",
            "Normalize para um único final (LF no repositório) e fixe "
            "com .gitattributes eol=lf.",
            ["U+000D CARRIAGE RETURN", "U+000A LINE FEED"]))
    elif cr_solto:
        achados.append(Achado(
            "crlf-misto", "medio", nome, 1, 1, "%d CR solto" % cr_solto,
            "Finais de linha só com CR (estilo Mac clássico).",
            "Normalize para LF.",
            ["U+000D CARRIAGE RETURN"]))

    linhas = texto.split("\n")
    ind_tab = ind_espaco = 0
    primeira_tab = primeira_espaco = None
    for n, linha_txt in enumerate(linhas, 1):
        if linha_txt.startswith("\t"):
            ind_tab += 1
            primeira_tab = primeira_tab or n
        elif linha_txt.startswith("  "):
            ind_espaco += 1
            primeira_espaco = primeira_espaco or n
    if ind_tab and ind_espaco:
        achados.append(Achado(
            "tab-espaco", "baixo", nome, primeira_espaco or 1, 1,
            "%d linhas com tab × %d com espaços" % (ind_tab, ind_espaco),
            "Indentação mistura tabs e espaços no mesmo arquivo.",
            "Escolha um estilo e aplique no arquivo inteiro "
            "(editorconfig ajuda).",
            ["U+0009 CHARACTER TABULATION", "U+0020 SPACE"]))

    # Mojibake.
    for m in _RE_MOJIBAKE.finditer(texto):
        linha, coluna = _pos(texto, m.start())
        bruto = m.group(0)
        conserto = _conserta_mojibake(bruto)
        achados.append(Achado(
            "mojibake", "medio", nome, linha, coluna,
            _trecho_linha(texto, m.start()),
            "Sequência %r parece UTF-8 lido como Latin-1/Windows-1252."
            % bruto,
            "Antes: %s → depois: %s (recodifique a origem, não só o "
            "trecho)." % (bruto, conserto),
            [nome_codepoint(c) for c in bruto]))

    # Caractere a caractere: invisíveis, bidi, controle, NFD, aspas.
    for i, ch in enumerate(texto):
        linha, coluna = _pos(texto, i)
        if ch in BIDI:
            achados.append(Achado(
                "bidi", "alto", nome, linha, coluna,
                _trecho_linha(texto, i),
                "Controle bidirecional pode fazer o código exibido diferir "
                "do executado (Trojan Source, CVE-2021-42574).",
                "Remova o caractere; se for texto RTL legítimo, isole em "
                "string de dados e documente.",
                [nome_codepoint(ch)]))
        elif ch in INVISIVEIS and not (ch == "\ufeff" and i == 0):
            achados.append(Achado(
                "invisivel", "medio", nome, linha, coluna,
                _trecho_linha(texto, i),
                "Caractere invisível %s embutido no texto; quebra buscas, "
                "comparações e revisões." % INVISIVEIS[ch],
                "Remova o caractere ou substitua por espaço comum, se a "
                "intenção era separar palavras.",
                [nome_codepoint(ch)]))
        elif unicodedata.category(ch) == "Cc" and ch not in "\t\n\r":
            achados.append(Achado(
                "invisivel", "alto", nome, linha, coluna,
                _trecho_linha(texto, i),
                "Caractere de controle cru no arquivo de texto.",
                "Remova o byte de controle ou represente como escape "
                "explícito (\\x%02x)." % ord(ch),
                [nome_codepoint(ch)]))
        elif unicodedata.combining(ch):
            base = texto[i - 1] if i else ""
            composto = unicodedata.normalize("NFC", base + ch)
            achados.append(Achado(
                "nfd", "baixo", nome, linha, coluna,
                _trecho_linha(texto, i),
                "Acento combinante após %r: o texto está em NFD, então "
                "buscas e comparações com NFC falham." % base,
                "Normalize para NFC: %r + %s vira %r."
                % (base, nome_codepoint(ch), composto),
                [nome_codepoint(ch)]))
        elif ch in ASPAS and ext in EXTENSOES_CODIGO:
            achados.append(Achado(
                "aspas-tipograficas", "medio", nome, linha, coluna,
                _trecho_linha(texto, i),
                "Aspa tipográfica %s em arquivo de código; parsers "
                "esperam aspas retas." % nome_codepoint(ch),
                "Antes: %s → depois: %s" % (ch, ASPAS[ch]),
                [nome_codepoint(ch)]))
        elif ch == "\u200d":
            antes = texto[i - 1] if i else ""
            depois = texto[i + 1] if i + 1 < len(texto) else ""
            if not (_eh_emoji(antes) and _eh_emoji(depois)):
                achados.append(Achado(
                    "emoji-quebrado", "medio", nome, linha, coluna,
                    _trecho_linha(texto, i),
                    "ZERO WIDTH JOINER solto, sem emoji dos dois lados; a "
                    "sequência não compõe e sobra um invisível.",
                    "Remova o ZWJ ou complete a sequência de emoji.",
                    [nome_codepoint(ch)]))
        elif ch == "\ufe0f":
            antes = texto[i - 1] if i else ""
            if not antes or antes.isspace() or unicodedata.category(antes) == "Cc":
                achados.append(Achado(
                    "emoji-quebrado", "baixo", nome, linha, coluna,
                    _trecho_linha(texto, i),
                    "VARIATION SELECTOR-16 órfão, sem caractere base.",
                    "Remova o seletor ou junte-o ao emoji pretendido.",
                    [nome_codepoint(ch)]))
        elif 0x1F3FB <= ord(ch) <= 0x1F3FF:
            antes = texto[i - 1] if i else ""
            if not _eh_emoji(antes):
                achados.append(Achado(
                    "emoji-quebrado", "baixo", nome, linha, coluna,
                    _trecho_linha(texto, i),
                    "Modificador de tom de pele órfão, sem emoji base.",
                    "Remova o modificador ou junte-o ao emoji pretendido.",
                    [nome_codepoint(ch)]))

    # Indicadores regionais (bandeiras) em número ímpar.
    regionais = [i for i, c in enumerate(texto)
                 if 0x1F1E6 <= ord(c) <= 0x1F1FF]
    if len(regionais) % 2 == 1:
        i = regionais[-1]
        linha, coluna = _pos(texto, i)
        achados.append(Achado(
            "emoji-quebrado", "baixo", nome, linha, coluna,
            _trecho_linha(texto, i),
            "Indicador regional sem par: bandeira incompleta.",
            "Complete o par de indicadores ou remova o solto.",
            [nome_codepoint(texto[i])]))

    # Homóglifos: token misturando latino com cirílico/grego parecido.
    for m in _RE_IDENT.finditer(texto):
        token = m.group(0)
        suspeitos = [c for c in token if c in HOMOGLIFOS]
        latinos = [c for c in token if c.isascii() and c.isalpha()]
        if suspeitos and latinos:
            linha, coluna = _pos(texto, m.start())
            conserto = "".join(HOMOGLIFOS.get(c, c) for c in token)
            achados.append(Achado(
                "homoglifo", "alto", nome, linha, coluna,
                _trecho_linha(texto, m.start()),
                "Identificador %r mistura latino com %s, que imita %r. "
                "Visualmente igual, semanticamente outro nome."
                % (token, nome_codepoint(suspeitos[0]),
                   HOMOGLIFOS[suspeitos[0]]),
                "Antes: %s → depois: %s (só letras latinas)."
                % (token, conserto),
                [nome_codepoint(c) for c in suspeitos]))

    achados.sort(key=lambda a: (a.linha, a.coluna, a.tipo))
    return achados, len(linhas)


def auditar_texto(nome: str, texto: str) -> tuple:
    return auditar_bytes(nome, texto.encode("utf-8"))


def auditar_caminho(caminho: str) -> Resultado:
    resultado = Resultado()
    if os.path.isfile(caminho):
        alvos = [caminho]
    elif os.path.isdir(caminho):
        alvos = []
        for raiz, dirs, arquivos in os.walk(caminho):
            dirs[:] = sorted(d for d in dirs if d not in IGNORAR_DIRS)
            for arq in sorted(arquivos):
                if os.path.splitext(arq)[1].lower() in EXTENSOES_TEXTO:
                    alvos.append(os.path.join(raiz, arq))
    else:
        raise FileNotFoundError(caminho)
    for alvo in alvos:
        with open(alvo, "rb") as fh:
            dados = fh.read()
        nome = os.path.relpath(alvo, caminho) if os.path.isdir(caminho) \
            else os.path.basename(alvo)
        achados, linhas = auditar_bytes(nome, dados)
        resultado.arquivos += 1
        resultado.linhas += linhas
        resultado.achados.extend(achados)
    return resultado


# ----------------------------------------------------------------------- demo

def arquivos_demo() -> dict:
    """Exemplo embutido, gerado por escapes para não corromper o repo."""
    cardapio = (
        "# cardápio da loja\n"
        "item = \"caf\u00c3\u00a9 coado\"  # mojibake clássico\n"
        "sobremesa = \"ac\u0327ai\u0301 da casa\"  # NFD\n"
        "aviso = \u201cpromo\u00e7\u00e3o do dia\u201d\n"
        "p\u0430gamento = \"pix\"  # homóglifo cirílico\n"
        "codigo = \"AB\u200bCD\"  # zero-width escondido\n"
        "acesso = \"admin\"  # \u202eetnemadivni otreba\u202c\n"
        "saudacao = \"olá, açaí e coração em NFC correto\"\n"
    )
    dados = (
        b"\xef\xbb\xbfnome;preco\r\n"
        b"caf\xc3\xa9;12,50\n"
        b"p\xc3\xa3o de queijo;8,00\r\n"
        b"\tcoluna com tab\n"
        b"  coluna com espacos\n"
        b"suco\xc2\xadnatural;9,00\n"
    )
    texto = (
        "# texto correto\n"
        "Português acentuado em NFC: açaí, coração, ônibus, você.\n"
        "Emoji composto válido: família \U0001F468\u200d\U0001F469\u200d"
        "\U0001F467 e coração \u2764\ufe0f.\n"
        "Mas este ZWJ ficou solto no fim da frase \u200d\n"
    )
    return {
        "cardapio.py": cardapio.encode("utf-8"),
        "dados.csv": dados,
        "texto.md": texto.encode("utf-8"),
    }


def demo() -> Resultado:
    resultado = Resultado()
    for nome, dados in arquivos_demo().items():
        achados, linhas = auditar_bytes(nome, dados)
        resultado.arquivos += 1
        resultado.linhas += linhas
        resultado.achados.extend(achados)
    return resultado
