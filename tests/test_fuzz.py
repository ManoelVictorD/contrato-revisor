"""Fuzzing leve do parser (baseline A46).

O contrato é entrada não confiável: o segmentador e o motor de regras
têm que aguentar qualquer texto sem quebrar, travar ou vazar exceção
não tratada. Este teste gera entradas aleatórias (incluindo bytes
estranhos, numeração quebrada e trechos de cláusulas reais) e verifica
que a análise sempre termina com um resultado válido.
"""

from __future__ import annotations

import random
import string

from contrato_revisor.grafo import revisar_contrato
from contrato_revisor.llm import ProvedorLLM
from contrato_revisor.regras import analisar_clausula
from contrato_revisor.segmentacao import segmentar
from contrato_revisor.validacao import EntradaInvalida

FRAGMENTOS = [
    "CLÁUSULA PRIMEIRA — DO OBJETO",
    "multa rescisória de 50%",
    "foro exclusivo da comarca de",
    "renovação automática",
    "Art. 1º",
    "1. Do preço",
    "juros de mora de 5% ao mês",
    "renúncia a qualquer direito",
    "§ 1º",
    "ª",
    "\n\n\n",
    "x" * 500,
]


def _entrada_aleatoria(rng: random.Random) -> str:
    partes = []
    for _ in range(rng.randint(1, 12)):
        escolha = rng.random()
        if escolha < 0.5:
            partes.append(rng.choice(FRAGMENTOS))
        elif escolha < 0.8:
            tamanho = rng.randint(1, 60)
            partes.append("".join(rng.choice(string.printable) for _ in range(tamanho)))
        else:
            partes.append("".join(chr(rng.randint(0, 0x2FFF)) for _ in range(rng.randint(1, 40))))
    return "\n".join(partes)


def test_fuzz_segmentacao_e_regras_nunca_quebram():
    rng = random.Random(20261211)
    for _ in range(300):
        texto = _entrada_aleatoria(rng)
        try:
            clausulas = segmentar(texto)
        except EntradaInvalida:
            # Texto vazio após a limpeza: rejeição válida, não é crash.
            continue
        assert isinstance(clausulas, list)
        for clausula in clausulas:
            achados = analisar_clausula(clausula)
            assert isinstance(achados, list)


def test_fuzz_grafo_completo_com_texto_estranho():
    rng = random.Random(42)
    for _ in range(5):
        texto = _entrada_aleatoria(rng)
        if len(texto.strip()) < 10:
            continue
        relatorio = revisar_contrato(texto, ProvedorLLM("mock"))
        assert relatorio.total_clausulas >= 1
        assert relatorio.veredito
