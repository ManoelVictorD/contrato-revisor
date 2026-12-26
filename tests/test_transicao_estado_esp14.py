"""ESP-14 (ISTQB 4.2.4), 2026-12-26: transição de estado do grafo.

Estados: ingestão, segmentação, análise, checkpoint humano e
relatório, com o desvio para rejeitado. Eventos: iniciar a revisão,
aprovar no checkpoint e rejeitar no checkpoint. Transições válidas
conferidas: iniciar para no checkpoint sem relatório, aprovar emite
o relatório e rejeitar encerra sem relatório. Cobertura: 3 de 3
caminhos do modelo e a transição inválida de emitir relatório sem
decisão humana, que o grafo não permite porque ele interrompe antes.
"""

from pathlib import Path

from contrato_revisor.grafo import GrafoRevisao
from contrato_revisor.llm import ProvedorLLM

EXEMPLOS = Path(__file__).resolve().parents[1] / "examples"
ABUSIVO = (EXEMPLOS / "contrato-abusivo.txt").read_text(encoding="utf-8")


def test_iniciar_para_no_checkpoint_sem_relatorio():
    grafo = GrafoRevisao(ProvedorLLM("mock"))
    estado, _thread = grafo.iniciar(ABUSIVO)
    assert estado["etapas"] == ["ingestao", "segmentacao", "analise"]
    assert not estado.get("relatorio_md")
    assert not estado.get("veredito")


def test_aprovar_no_checkpoint_emite_relatorio():
    grafo = GrafoRevisao(ProvedorLLM("mock"))
    _estado, thread = grafo.iniciar(ABUSIVO)
    estado = grafo.retomar(thread, aprovado=True, revisor="Revisora Teste")
    assert estado["etapas"][-1] == "relatorio"
    assert estado["relatorio_md"]
    assert estado["aprovado_humano"] is True


def test_rejeitar_no_checkpoint_encerra_sem_relatorio():
    grafo = GrafoRevisao(ProvedorLLM("mock"))
    _estado, thread = grafo.iniciar(ABUSIVO)
    estado = grafo.retomar(thread, aprovado=False, revisor="Revisor Teste")
    assert estado["etapas"][-1] == "checkpoint_humano"
    assert not estado.get("relatorio_md")
    assert not estado.get("veredito")
