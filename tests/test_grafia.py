"""Testes do ARA 466 Grafia (unittest, sem rede)."""

import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from grafia.core import auditar_bytes, auditar_caminho, auditar_texto, demo
from grafia.grafico import grafico_svg
from grafia.server import Manipulador
from grafia.web import pagina

RAIZ = os.path.join(os.path.dirname(__file__), "..")


def tipos(nome, dados):
    if isinstance(dados, str):
        achados, _ = auditar_texto(nome, dados)
    else:
        achados, _ = auditar_bytes(nome, dados)
    return achados


class TestDemo(unittest.TestCase):
    def test_ancoras(self):
        r = demo()
        self.assertEqual(r.arquivos, 3)
        self.assertEqual(r.linhas, 21)
        self.assertEqual(len(r.achados), 14)
        self.assertEqual(r.nota, 14)
        self.assertEqual(r.risco, "alto")
        self.assertEqual(r.por_severidade(),
                         {"alto": 3, "medio": 7, "baixo": 4, "info": 0})
        self.assertEqual(r.por_tipo(), {
            "aspas-tipograficas": 2, "bidi": 2, "bom": 1,
            "crlf-misto": 1, "emoji-quebrado": 1, "homoglifo": 1,
            "invisivel": 2, "mojibake": 1, "nfd": 2, "tab-espaco": 1})

    def test_demo_deterministica(self):
        self.assertEqual(demo().para_dict(), demo().para_dict())

    def test_evidencia_com_posicao_e_codepoint(self):
        r = demo()
        homo = [a for a in r.achados if a.tipo == "homoglifo"][0]
        self.assertEqual((homo.arquivo, homo.linha, homo.coluna),
                         ("cardapio.py", 5, 1))
        self.assertIn("U+0430", homo.codepoints[0])
        self.assertIn("pagamento", homo.sugestao)


class TestDeteccoes(unittest.TestCase):
    def test_mojibake_cafe(self):
        achados = tipos("a.py", 'item = "caf\u00c3\u00a9"\n')
        self.assertEqual([a.tipo for a in achados], ["mojibake"])
        self.assertIn("é", achados[0].sugestao)

    def test_mojibake_aspas_windows1252(self):
        achados = tipos("a.txt", "disse \u00e2\u20ac\u0153oi\u00e2\u20ac\n")
        self.assertTrue(any(a.tipo == "mojibake" for a in achados))

    def test_nfd(self):
        achados = tipos("a.txt", "ac\u0327ai\u0301\n")
        self.assertEqual([a.tipo for a in achados], ["nfd", "nfd"])

    def test_invisiveis(self):
        achados = tipos("a.txt", "AB\u200bCD\u00adEF\u2060G\n")
        self.assertEqual([a.tipo for a in achados],
                         ["invisivel"] * 3)

    def test_controle_cru(self):
        achados = tipos("a.txt", "oi\x07tudo\n")
        self.assertEqual(achados[0].tipo, "invisivel")
        self.assertEqual(achados[0].severidade, "alto")

    def test_bidi_trojan_source(self):
        achados = tipos("a.py", 'x = "a"  # \u202eoculto\u202c\n')
        self.assertEqual([a.tipo for a in achados], ["bidi", "bidi"])
        self.assertTrue(all(a.severidade == "alto" for a in achados))

    def test_homoglifo_cirilico_e_grego(self):
        self.assertEqual(tipos("a.py", "p\u0430gamento = 1\n")[0].tipo,
                         "homoglifo")
        self.assertEqual(tipos("a.py", "c\u03bfnta = 1\n")[0].tipo,
                         "homoglifo")

    def test_bom_utf8_e_utf16(self):
        self.assertEqual(tipos("a.txt", b"\xef\xbb\xbfoi\n")[0].tipo, "bom")
        achados = tipos("a.txt", "oi\n".encode("utf-16"))
        self.assertEqual(achados[0].tipo, "bom")

    def test_bytes_invalidos(self):
        achados = tipos("a.txt", b"caf\xe9 em latin-1\n")
        self.assertTrue(any(a.tipo == "codificacao" for a in achados))

    def test_crlf_misto_e_puro(self):
        self.assertTrue(any(a.tipo == "crlf-misto"
                            for a in tipos("a.csv", b"a\r\nb\n")))
        self.assertEqual(tipos("a.csv", b"a\r\nb\r\n"), [])
        self.assertEqual(tipos("a.csv", b"a\nb\n"), [])

    def test_tab_espaco(self):
        achados = tipos("a.py", "\tx = 1\n  y = 2\n")
        self.assertEqual([a.tipo for a in achados], ["tab-espaco"])
        self.assertEqual(tipos("a.py", "    x = 1\n    y = 2\n"), [])

    def test_aspas_so_em_codigo(self):
        self.assertEqual(
            len(tipos("a.py", "x = \u201coi\u201d\n")), 2)
        self.assertEqual(tipos("a.md", "Ele disse \u201coi\u201d.\n"), [])

    def test_emoji_quebrado(self):
        self.assertEqual(tipos("a.md", "solto \u200d\n")[0].tipo,
                         "emoji-quebrado")
        self.assertEqual(tipos("a.md", "\ufe0f orfao\n")[0].tipo,
                         "emoji-quebrado")
        self.assertEqual(tipos("a.md", "tom \U0001F3FD solto\n")[0].tipo,
                         "emoji-quebrado")
        self.assertEqual(tipos("a.md", "bandeira \U0001F1E7\n")[0].tipo,
                         "emoji-quebrado")

    def test_emoji_valido_nao_acusa(self):
        texto = ("família \U0001F468\u200d\U0001F469\u200d\U0001F467 "
                 "coração \u2764\ufe0f bandeira "
                 "\U0001F1E7\U0001F1F7 polegar \U0001F44D\U0001F3FD\n")
        self.assertEqual(tipos("a.md", texto), [])

    def test_portugues_correto_nao_acusa(self):
        texto = ("Açaí, coração, ônibus, você, lição, açúcar, "
                 "manhã, avô, três, órgão.\n"
                 "def função(ação):\n    return 'ção'\n")
        self.assertEqual(tipos("a.py", texto), [])

    def test_texto_rtl_sem_override_nao_acusa(self):
        self.assertEqual(tipos("a.txt", "שלום עולם\n"), [])


class TestScanPasta(unittest.TestCase):
    def test_scan_exemplo_seguro(self):
        r = auditar_caminho(os.path.join(RAIZ, "exemplo"))
        self.assertGreaterEqual(r.arquivos, 1)
        # O exemplo em disco é seguro: nenhum achado alto.
        self.assertEqual(r.por_severidade()["alto"], 0)

    def test_caminho_inexistente(self):
        with self.assertRaises(FileNotFoundError):
            auditar_caminho(os.path.join(RAIZ, "nao-existe-466"))


class TestGraficoEPagina(unittest.TestCase):
    def test_grafico_byte_a_byte(self):
        with open(os.path.join(RAIZ, "assets", "grafico.svg"),
                  encoding="utf-8") as fh:
            self.assertEqual(fh.read(), grafico_svg())
        self.assertTrue(grafico_svg().endswith("\n"))

    def test_pagina_offline_e_unica(self):
        html = pagina()
        self.assertIn("Caixa de tipos", html)
        self.assertIn("Componedor de latão", html)
        self.assertNotIn("http://", html.replace("127.0.0.1", ""))
        self.assertNotIn("https://", html)
        self.assertNotIn("@import", html)


class TestAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), Manipulador)
        cls.porta = cls.servidor.server_address[1]
        cls.fio = threading.Thread(target=cls.servidor.serve_forever,
                                   daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def _req(self, caminho, metodo="GET", corpo=None):
        dados = corpo.encode() if isinstance(corpo, str) else corpo
        req = urllib.request.Request(
            "http://127.0.0.1:%d%s" % (self.porta, caminho),
            data=dados, method=metodo,
            headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status, resp.read().decode()
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode()

    def test_rotas(self):
        codigo, corpo = self._req("/")
        self.assertEqual(codigo, 200)
        self.assertIn("GRAFIA", corpo)
        codigo, corpo = self._req("/api/saude")
        self.assertEqual((codigo, json.loads(corpo)["ok"]), (200, True))
        codigo, corpo = self._req("/api/demo")
        dados = json.loads(corpo)
        self.assertEqual((codigo, dados["nota"], dados["total_achados"]),
                         (200, 14, 14))

    def test_scan_texto(self):
        codigo, corpo = self._req(
            "/api/scan", "POST",
            json.dumps({"texto": "caf\u00c3\u00a9 \u200b",
                        "nome": "x.txt"}))
        dados = json.loads(corpo)
        self.assertEqual(codigo, 200)
        self.assertEqual(dados["total_achados"], 2)

    def test_erros(self):
        self.assertEqual(self._req("/nada")[0], 404)
        self.assertEqual(self._req("/api/demo", "POST", "{}")[0], 405)
        self.assertEqual(self._req("/api/scan", "GET")[0], 405)
        self.assertEqual(self._req("/api/scan", "POST", "não-json")[0], 400)
        self.assertEqual(self._req("/api/scan", "POST", "{}")[0], 400)
        self.assertEqual(
            self._req("/api/scan", "POST",
                      json.dumps({"caminho": "/nao/existe/466"}))[0], 400)


if __name__ == "__main__":
    unittest.main()
