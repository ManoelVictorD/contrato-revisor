"""Testes do grafo LangGraph: estados, checkpoint humano e veredito."""

from __future__ import annotations

from pathlib import Path

from contrato_revisor.grafo import GrafoRevisao, revisar_contrato
from contrato_revisor.llm import ProvedorLLM

EXEMPLOS = Path(__file__).resolve().parents[1] / "examples"
ABUSIVO = (EXEMPLOS / "contrato-abusivo.txt").read_text(encoding="utf-8")
EQUILIBRADO = (EXEMPLOS / "contrato-equilibrado.txt").read_text(encoding="utf-8")


def test_grafo_passa_por_todos_os_estados_ate_o_checkpoint():
    grafo = GrafoRevisao(ProvedorLLM("mock"))
    estado, thread_id = grafo.iniciar(ABUSIVO)
    # O nó do checkpoint foi interrompido antes de concluir: a etapa dele
    # só é registrada na retomada. Até aqui, só ingestão, segmentação e
    # análise concluíram — e a pontuação já está no estado interrompido.
    assert estado["etapas"] == ["ingestao", "segmentacao", "analise"]
    assert len(estado["clausulas"]) == 8
    assert len(estado["analises"]) == 8
    # O grafo parou no checkpoint: ainda não há relatório nem veredito.
    assert not estado.get("relatorio_md")
    assert not estado.get("veredito")
    assert estado["pontuacao_risco"] > 0
    # O estado persistido no checkpointer é o do checkpoint.
    atual = grafo.estado_atual(thread_id)
    assert atual["etapas"][-1] == "analise"
    assert atual["pontuacao_risco"] > 0


def test_checkpoint_aprovado_emite_relatorio_com_veredito_alto():
    grafo = GrafoRevisao(ProvedorLLM("mock"))
    _, thread_id = grafo.iniciar(ABUSIVO)
    estado = grafo.retomar(thread_id, aprovado=True, revisor="Maria Silva")
    assert estado["etapas"][-1] == "relatorio"
    assert "não assinar sem orientação jurídica" in estado["veredito"]
    assert "Maria Silva" in estado["relatorio_md"]
    assert "Multa desproporcional" in estado["relatorio_md"]
    assert estado["relatorio_json"]["total_clausulas"] == 8
    assert estado["relatorio_json"]["aprovado_humano"] is True


def test_checkpoint_rejeitado_nao_emite_relatorio():
    grafo = GrafoRevisao(ProvedorLLM("mock"))
    _, thread_id = grafo.iniciar(ABUSIVO)
    estado = grafo.retomar(thread_id, aprovado=False, revisor="João")
    assert not estado.get("relatorio_md")
    assert not estado.get("veredito")
    assert estado["etapas"][-1] == "checkpoint_humano"


def test_contrato_equilibrado_tem_veredito_sem_riscos():
    relatorio = revisar_contrato(EQUILIBRADO, ProvedorLLM("mock"))
    assert relatorio.pontuacao_risco == 0
    assert relatorio.total_achados == 0
    assert "Sem riscos relevantes" in relatorio.veredito
    assert relatorio.aprovado_humano is True


def test_contrato_abusivo_tem_veredito_critico():
    relatorio = revisar_contrato(ABUSIVO, ProvedorLLM("mock"))
    assert relatorio.pontuacao_risco >= 6
    assert relatorio.total_achados >= 10
    assert "não assinar" in relatorio.veredito
    contagem = relatorio.contagem_por_risco()
    assert contagem["critico"] >= 1


def test_revisao_rejeitada_levanta_erro_no_atalho():
    import pytest

    with pytest.raises(RuntimeError, match="rejeitada no checkpoint"):
        revisar_contrato(ABUSIVO, ProvedorLLM("mock"), aprovar=False)


def test_threads_isoladas_nao_misturam_estado():
    grafo = GrafoRevisao(ProvedorLLM("mock"))
    _, thread_a = grafo.iniciar(ABUSIVO)
    _, thread_b = grafo.iniciar(EQUILIBRADO)
    assert thread_a != thread_b
    estado_a = grafo.retomar(thread_a, aprovado=True, revisor="A")
    estado_b = grafo.retomar(thread_b, aprovado=True, revisor="B")
    assert estado_a["pontuacao_risco"] > 0
    assert estado_b["pontuacao_risco"] == 0


def test_texto_vazio_nao_gera_relatorio():
    grafo = GrafoRevisao(ProvedorLLM("mock"))
    estado, _ = grafo.iniciar("   ")
    assert estado.get("erro")
    assert not estado.get("relatorio_md")
