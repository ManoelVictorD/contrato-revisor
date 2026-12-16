"""Elevação onda 10 (16/12/2026): guarda anti-innerHTML dinâmico no
dashboard (docs/app.js) e anti-monolito de UI (>800 linhas).
Pausa de design 10:26: nenhum arquivo de interface alterado nesta onda."""

import pathlib
import re

RAIZ = pathlib.Path(__file__).resolve().parent.parent
UI = [RAIZ / "docs" / "app.js", RAIZ / "docs" / "index.html"]


def test_sem_innerhtml_dinamico_no_dashboard():
    for arquivo in UI:
        codigo = arquivo.read_text()
        assert not re.search(r"\.(innerHTML|outerHTML)\s*\+?=", codigo), arquivo
        assert "document.write" not in codigo, arquivo
        assert "dangerouslySetInnerHTML" not in codigo, arquivo


def test_sem_monolito_de_ui():
    for arquivo in UI:
        linhas = arquivo.read_text().count("\n") + 1
        assert linhas <= 800, f"{arquivo}: {linhas} linhas"
