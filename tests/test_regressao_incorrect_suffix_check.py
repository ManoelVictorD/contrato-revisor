"""Regressão dos alertas CodeQL js/incorrect-suffix-check (#17 e #18).

A checagem de extensão usava indexOf comparado ao comprimento menos o
sufixo: quando o sufixo não existe, indexOf devolve -1, que coincide
com o comprimento esperado para nomes curtos e aceita arquivo errado.
A forma correta é endsWith, que trata ausência e comprimento.
"""

import pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent


def test_incorrect_suffix_check_usa_endswith():
    codigo = (RAIZ / "docs" / "app.js").read_text(encoding="utf-8")
    assert 'nome.endsWith(".txt")' in codigo
    assert 'nome.endsWith(".md")' in codigo
    assert 'indexOf(".txt")' not in codigo
    assert 'indexOf(".md")' not in codigo


def test_incorrect_suffix_check_casos_limite():
    def aceita(nome):
        nome = nome.lower()
        return nome.endswith(".txt") or nome.endswith(".md")

    assert aceita("contrato.txt")
    assert aceita("CONTRATO.MD")
    assert not aceita("txt")
    assert not aceita("md")
    assert not aceita("contrato.txt.exe")
    assert not aceita("contrato.md.bak")
