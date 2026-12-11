"""Configuração comum dos testes."""

from __future__ import annotations

import sys
from pathlib import Path

# O pacote vive em src/ (layout src); os testes rodam sem instalação.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
