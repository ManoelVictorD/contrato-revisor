"""Testes da segmentação em cláusulas."""

from __future__ import annotations

from pathlib import Path

import pytest

from contrato_revisor.segmentacao import segmentar
from contrato_revisor.validacao import EntradaInvalida

EXEMPLOS = Path(__file__).resolve().parents[1] / "examples"


def test_segmenta_contrato_abusivo_em_oito_clausulas():
    texto = (EXEMPLOS / "contrato-abusivo.txt").read_text(encoding="utf-8")
    clausulas = segmentar(texto)
    assert len(clausulas) == 8
    assert clausulas[0].numero == 1
    assert "objeto" in clausulas[0].titulo.lower()
    assert "multa rescisória" in clausulas[2].texto.lower()


def test_segmenta_contrato_equilibrado():
    texto = (EXEMPLOS / "contrato-equilibrado.txt").read_text(encoding="utf-8")
    assert len(segmentar(texto)) == 8


def test_segmenta_artigos_numerados():
    texto = "Art. 1º Do objeto.\nO objeto é X.\n\nArt. 2º Do preço.\nO preço é Y."
    clausulas = segmentar(texto)
    assert len(clausulas) == 2
    assert clausulas[0].numero == 1
    assert "objeto" in clausulas[0].titulo.lower()


def test_segmenta_paragrafos_numerados_como_fallback():
    texto = "1. Do objeto\nO objeto é X.\n\n2. Do preço\nO preço é Y.\n\n3. Do prazo\nO prazo é Z."
    assert len(segmentar(texto)) == 3


def test_texto_sem_clausulas_vira_uma_so_clausula():
    texto = "As partes combinam que o serviço será prestado às segundas-feiras."
    clausulas = segmentar(texto)
    assert len(clausulas) == 1
    assert clausulas[0].numero == 1
    assert "segundas" in clausulas[0].texto


def test_texto_vazio_levanta_erro():
    with pytest.raises(EntradaInvalida):
        segmentar("   ")


def test_texto_malformado_nao_quebra():
    # Caracteres de controle, linhas sem sentido, numeração quebrada.
    texto = "CLÁUSULA 1 — X\x00\x01\x02\nconteúdo\n\n\nCLÁUSULA 3 — Y\nmais conteúdo"
    clausulas = segmentar(texto)
    assert len(clausulas) >= 1
    assert all(c.texto for c in clausulas)


def test_numeracao_romana():
    texto = "CLÁUSULA I — DO OBJETO\nTexto um.\n\nCLÁUSULA II — DO PREÇO\nTexto dois."
    clausulas = segmentar(texto)
    assert [c.numero for c in clausulas] == [1, 2]


# --- Auditoria 14/12 (bloco B): preâmbulo e tetos ---
def test_preambulo_com_risco_vira_clausula_zero():
    texto = (
        "CONTRATO DE SERVIÇOS\nMulta rescisória de 50% no preâmbulo.\n\n"
        "CLÁUSULA PRIMEIRA — DO OBJETO\nO objeto é X.\n\n"
        "CLÁUSULA SEGUNDA — DO PREÇO\nO preço é Y."
    )
    clausulas = segmentar(texto)
    assert clausulas[0].numero == 0
    assert "Multa rescisória de 50%" in clausulas[0].texto
    assert [c.numero for c in clausulas] == [0, 1, 2]


def test_teto_de_clausulas_aplicado():
    texto = "\n\n".join(f"CLÁUSULA {i} — X\nTexto da cláusula {i}." for i in range(1, 502))
    with pytest.raises(EntradaInvalida):
        segmentar(texto)


def test_teto_de_tamanho_da_clausula_aplicado():
    texto = "CLÁUSULA 1 — X\n" + "a" * 20_001 + "\n\nCLÁUSULA 2 — Y\nTexto."
    with pytest.raises(EntradaInvalida):
        segmentar(texto)
