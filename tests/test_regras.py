"""Testes do catálogo de regras de cláusulas abusivas."""

from __future__ import annotations

from pathlib import Path

from contrato_revisor.modelos import Clausula, NivelRisco
from contrato_revisor.regras import REGRAS, analisar_clausula, catalogo_regras

EXEMPLOS = Path(__file__).resolve().parents[1] / "examples"


def _clausula(texto: str) -> Clausula:
    return Clausula(numero=1, titulo="", texto=texto)


def _ids(texto: str) -> set[str]:
    return {a.regra_id for a in analisar_clausula(_clausula(texto))}


def test_catalogo_tem_todas_as_regras_com_base_legal():
    catalogo = catalogo_regras()
    assert len(catalogo) == len(REGRAS)
    assert len(REGRAS) >= 10
    for item in catalogo:
        assert item["id"] and item["titulo"] and item["base_legal"]
        assert "CDC" in item["base_legal"] or "CC" in item["base_legal"]


def test_multa_desproporcional_agravada_para_critico():
    achados = analisar_clausula(_clausula("Multa rescisória de 50% do valor total do contrato."))
    assert len(achados) == 1
    assert achados[0].regra_id == "multa-desproporcional"
    assert achados[0].risco is NivelRisco.CRITICO
    assert "CDC" in achados[0].base_legal


def test_multa_pequena_e_moratoria_legal_nao_disparam():
    assert _ids("Multa moratória de 2% sobre o valor da prestação.") == set()
    assert _ids("Juros de mora de 1% ao mês.") == set()


def test_juros_abusivos():
    ids = _ids("Em caso de atraso incidem juros de mora de 5% ao mês.")
    assert "juros-mora-abusivos" in ids


def test_foro_distante_exclusivo():
    texto = (
        "Fica eleito o foro exclusivo da comarca de São Paulo/SP, "
        "com renúncia expressa a qualquer outro."
    )
    ids = _ids(texto)
    assert "foro-distante" in ids


def test_foro_no_domicilio_nao_dispara():
    assert _ids("Fica eleito o foro da comarca do domicílio da CONTRATANTE.") == set()


def test_renovacao_automatica():
    assert "renovacao-automatica" in _ids(
        "O contrato renova-se automaticamente por iguais períodos."
    )


def test_limitacao_responsabilidade_unilateral():
    ids = _ids(
        "A contratada não se responsabiliza por qualquer dano, isenta de qualquer responsabilidade."
    )
    assert "limitacao-responsabilidade-unilateral" in ids


def test_rescisao_unilateral():
    assert "rescisao-unilateral" in _ids(
        "A contratada poderá rescindir unilateralmente a qualquer tempo, sem aviso."
    )


def test_reajuste_unilateral():
    assert "reajuste-unilateral" in _ids(
        "O preço poderá ser alterado a seu exclusivo critério, sem aviso."
    )


def test_renuncia_direitos_e_critica():
    achados = analisar_clausula(
        _clausula("A contratante renuncia a qualquer direito a reembolso ou indenização.")
    )
    assert any(a.regra_id == "renuncia-direitos" and a.risco is NivelRisco.CRITICO for a in achados)


def test_arbitragem_imposta():
    assert "arbitragem-imposta" in _ids(
        "As disputas serão resolvidas exclusivamente por arbitragem compulsória."
    )


def test_onus_prova_invertido():
    assert "onus-prova-invertido" in _ids(
        "Caberá ao consumidor provar qualquer irregularidade nos serviços."
    )


def test_alteracao_unilateral():
    assert "alteracao-unilateral" in _ids(
        "A fornecedora reserva-se o direito de alterar as condições unilateralmente."
    )


def test_confidencialidade_excessiva():
    assert "confidencialidade-excessiva" in _ids(
        "O contratante não poderá divulgar o contrato, sob pena de multa de R$ 10.000,00."
    )


def test_fidelidade_multa():
    assert "fidelidade-multa" in _ids(
        "Fidelidade de 12 meses, com multa por cancelamento antecipado."
    )


def test_aceitacao_tacita():
    assert "tacita-aceitacao" in _ids("O silêncio será considerado aceitação do novo valor.")


def test_clausula_limpa_nao_tem_achados():
    texto = (
        "O preço mensal é de R$ 900,00, pago até o dia 10 de cada mês. "
        "O prazo é de 6 meses e a renovação depende de acordo escrito entre as partes."
    )
    assert analisar_clausula(_clausula(texto)) == []


def test_contrato_abusivo_tem_achados_em_quase_todas_as_clausulas():
    from contrato_revisor.segmentacao import segmentar

    texto = (EXEMPLOS / "contrato-abusivo.txt").read_text(encoding="utf-8")
    clausulas = segmentar(texto)
    com_achados = sum(1 for c in clausulas if analisar_clausula(c))
    assert com_achados >= 6
    criticos = [a for c in clausulas for a in analisar_clausula(c) if a.risco is NivelRisco.CRITICO]
    assert criticos, "o contrato abusivo precisa ter ao menos um achado crítico"


def test_contrato_equilibrado_nao_tem_achados():
    from contrato_revisor.segmentacao import segmentar

    texto = (EXEMPLOS / "contrato-equilibrado.txt").read_text(encoding="utf-8")
    clausulas = segmentar(texto)
    assert all(not analisar_clausula(c) for c in clausulas)


def test_achados_citam_apenas_leis_sem_jurisprudencia_inventada():
    for regra in REGRAS:
        assert "STJ" not in regra.base_legal
        assert "STF" not in regra.base_legal
        assert "REsp" not in regra.base_legal
