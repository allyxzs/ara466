"""ARA 466 Grafia — auditor local de texto, codificação e Unicode."""

from .core import Achado, Resultado, auditar_bytes, auditar_caminho, demo

__all__ = ["Achado", "Resultado", "auditar_bytes", "auditar_caminho", "demo"]
__version__ = "1.0.0"
