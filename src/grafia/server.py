"""Servidor web local do ARA 466 Grafia — só 127.0.0.1:4660."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .core import auditar_caminho, auditar_texto, demo
from .web import pagina

HOST = "127.0.0.1"
PORTA = 4660


def _resultado_demo() -> dict:
    return demo().para_dict()


class Manipulador(BaseHTTPRequestHandler):
    server_version = "ARA466-Grafia"

    def log_message(self, *args):  # silêncio no terminal
        pass

    def _envia(self, codigo: int, corpo: bytes, tipo: str):
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def _json(self, codigo: int, obj: dict):
        self._envia(codigo, json.dumps(obj, ensure_ascii=False).encode(),
                    "application/json; charset=utf-8")

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._envia(200, pagina().encode(),
                        "text/html; charset=utf-8")
        elif self.path == "/api/saude":
            self._json(200, {"ok": True, "agente": "ara466-grafia",
                             "porta": PORTA})
        elif self.path == "/api/demo":
            self._json(200, _resultado_demo())
        elif self.path == "/api/scan":
            self._json(405, {"erro": "use POST /api/scan"})
        else:
            self._json(404, {"erro": "rota não encontrada: " + self.path})

    def do_POST(self):
        if self.path != "/api/scan":
            if self.path in ("/", "/api/demo", "/api/saude"):
                self._json(405, {"erro": "método não permitido aqui"})
            else:
                self._json(404, {"erro": "rota não encontrada: " + self.path})
            return
        tamanho = int(self.headers.get("Content-Length") or 0)
        bruto = self.rfile.read(tamanho) if tamanho else b""
        try:
            pedido = json.loads(bruto.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            self._json(400, {"erro": "JSON inválido"})
            return
        if not isinstance(pedido, dict):
            self._json(400, {"erro": "esperado objeto JSON"})
            return
        if "texto" in pedido:
            if not isinstance(pedido["texto"], str):
                self._json(400, {"erro": "campo texto deve ser string"})
                return
            nome = pedido.get("nome") or "trecho.txt"
            achados, linhas = auditar_texto(str(nome), pedido["texto"])
            from .core import Resultado
            r = Resultado(arquivos=1, linhas=linhas, achados=achados)
            self._json(200, r.para_dict())
        elif "caminho" in pedido:
            try:
                r = auditar_caminho(str(pedido["caminho"]))
            except FileNotFoundError:
                self._json(400, {"erro": "caminho não encontrado"})
                return
            self._json(200, r.para_dict())
        else:
            self._json(400, {"erro": "informe texto ou caminho"})

    def do_PUT(self):
        self._json(405, {"erro": "método não permitido"})

    def do_DELETE(self):
        self._json(405, {"erro": "método não permitido"})


def servir(host: str = HOST, porta: int = PORTA):
    servidor = ThreadingHTTPServer((host, porta), Manipulador)
    print("ARA 466 Grafia em http://%s:%d (Ctrl+C para parar)"
          % (host, porta))
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()
