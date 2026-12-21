"""Regressão 2026-12-21 (AUD-04): CLS 0,111 em 390 porque o skeleton de
carregando era removido do fluxo na inicialização e a lista de regras
nascia pelo JS sem reserva, deslocando o conteúdo visível."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CSS = (RAIZ / "docs/styles.css").read_text(encoding="utf-8")


def test_skeleton_em_overlay_fixo_remover_nao_desloca():
    assert ".estado-carregando{position:fixed;" in CSS


def test_lista_de_regras_tem_altura_reservada_nas_larguras():
    assert "#lista-regras{min-height:398px}" in CSS
    assert "#lista-regras{min-height:470px}" in CSS
    assert "#lista-regras{min-height:976px}" in CSS
