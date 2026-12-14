"""Testes do relatório (Markdown e JSON) e da validação de entrada."""

from __future__ import annotations

import json

import pytest

from contrato_revisor.grafo import revisar_contrato
from contrato_revisor.llm import ProvedorLLM
from contrato_revisor.modelos import (
    AnaliseClausula,
    Clausula,
    NivelRisco,
    Relatorio,
)
from contrato_revisor.regras import analisar_clausula
from contrato_revisor.relatorio import (
    AVISO_LEGAL,
    escapar_html,
    para_json,
    para_markdown,
)
from contrato_revisor.validacao import (
    EntradaInvalida,
    TAMANHO_MAXIMO_TEXTO,
    validar_nome_arquivo,
    validar_texto,
)


def _relatorio_exemplo() -> Relatorio:
    clausula = Clausula(numero=3, titulo="DA MULTA", texto="Multa rescisória de 50%.")
    analise = AnaliseClausula(clausula=clausula, achados=analisar_clausula(clausula))
    limpa = Clausula(numero=1, titulo="DO OBJETO", texto="O objeto é X.")
    return Relatorio(
        titulo_contrato="Contrato de exemplo",
        total_clausulas=2,
        analises=[AnaliseClausula(clausula=limpa), analise],
        veredito="Risco alto — não assinar sem orientação jurídica.",
        pontuacao_risco=5,
        aprovado_humano=True,
        revisor_humano="Maria Silva",
    )


def test_markdown_tem_veredito_contagem_e_aviso_legal():
    md = para_markdown(_relatorio_exemplo())
    assert "Risco alto" in md
    assert "Maria Silva" in md
    assert "Multa desproporcional" in md
    assert "CDC" in md
    assert AVISO_LEGAL in md
    assert "Crítico: 1" in md


def test_json_e_serializavel_e_completo():
    dados = para_json(_relatorio_exemplo())
    texto = json.dumps(dados, ensure_ascii=False)
    assert json.loads(texto)["total_achados"] == 1
    assert dados["clausulas"][1]["achados"][0]["regra_id"] == "multa-desproporcional"
    assert dados["aprovado_humano"] is True


def test_relatorio_do_grafo_tem_aviso_legal():
    relatorio = revisar_contrato(
        "CLÁUSULA PRIMEIRA — DO OBJETO\nO objeto é X.\n\n"
        "CLÁUSULA SEGUNDA — DA MULTA\nMulta rescisória de 50% do valor total.",
        ProvedorLLM("mock"),
    )
    from contrato_revisor.relatorio import para_markdown as md

    assert "aconselhamento jurídico" in md(relatorio)


def test_validar_texto_rejeita_vazio_e_gigante():
    with pytest.raises(EntradaInvalida):
        validar_texto("")
    with pytest.raises(EntradaInvalida):
        validar_texto(None)
    with pytest.raises(EntradaInvalida):
        validar_texto("x" * (TAMANHO_MAXIMO_TEXTO + 1))
    with pytest.raises(EntradaInvalida):
        validar_texto(123)


def test_validar_texto_remove_caracteres_de_controle():
    limpo = validar_texto("texto\x00com\x01controle\nnova linha")
    assert "\x00" not in limpo
    assert "nova linha" in limpo


def test_validar_nome_arquivo_bloqueia_path_traversal():
    assert validar_nome_arquivo("contrato.txt") == "contrato.txt"
    with pytest.raises(EntradaInvalida):
        validar_nome_arquivo("../../etc/passwd")
    with pytest.raises(EntradaInvalida):
        validar_nome_arquivo("contrato.pdf")
    with pytest.raises(EntradaInvalida):
        validar_nome_arquivo("")


def test_escapar_html_neutraliza_xss():
    assert escapar_html("<script>alert(1)</script>") == "&lt;script&gt;alert(1)&lt;/script&gt;"


def test_nivel_risco_pesos():
    assert NivelRisco.BAIXO.peso == 0
    assert NivelRisco.CRITICO.peso > NivelRisco.ALTO.peso > NivelRisco.MEDIO.peso


def test_markdown_escapa_titulo_hostil():
    from contrato_revisor.modelos import Achado, AnaliseClausula, Clausula, NivelRisco, Relatorio
    from contrato_revisor.relatorio import para_markdown

    relatorio = Relatorio(
        titulo_contrato="# Título\n<script>alert(1)</script> [clique](https://exemplo.invalid)",
        total_clausulas=1,
        analises=[
            AnaliseClausula(
                clausula=Clausula(numero=1, titulo="X | Y", texto="t"),
                achados=[
                    Achado(
                        regra_id="r",
                        titulo="**negrito**",
                        risco=NivelRisco.ALTO,
                        base_legal="CDC, art. 51",
                        explicacao="linha1\n# injeção",
                        recomendacao="ok",
                        trecho="<img src=x>",
                    )
                ],
            )
        ],
        veredito="Risco alto",
        pontuacao_risco=3,
        aprovado_humano=True,
        revisor_humano="[revisor](https://exemplo.invalid)",
    )
    md = para_markdown(relatorio)
    assert "<script>" not in md
    assert "[clique](https://exemplo.invalid)" not in md
    assert "\\# injeção" in md
    assert "<img" not in md
