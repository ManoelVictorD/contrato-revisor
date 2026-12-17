"""Grafo de agentes do Contrato Revisor (LangGraph).

Estados explícitos, na ordem:

    ingestão → segmentação → análise → checkpoint humano → relatório

O checkpoint humano é OBRIGATÓRIO: o grafo interrompe a execução
(``interrupt`` do LangGraph) antes do veredito final e só continua quando
um humano aprova ou rejeita a revisão. Sem a decisão humana não há
relatório — o veredito nunca é emitido sozinho pelo agente.

O estado do grafo é feito só de tipos serializáveis (str, int, bool,
list, dict): o checkpointer (MemorySaver) persiste o estado entre a
interrupção e a retomada sem depender de pickle de objetos próprios.
"""

from __future__ import annotations

import uuid
from typing import Any, Literal, TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph
from langgraph.types import Command, interrupt

from .llm import ProvedorLLM, analisar_com_llm
from .modelos import Achado, AnaliseClausula, Clausula, NivelRisco, Relatorio
from .segmentacao import segmentar
from .validacao import EntradaInvalida, validar_texto


class EstadoRevisao(TypedDict, total=False):
    """Estado do grafo — só tipos serializáveis."""

    texto: str
    titulo_contrato: str
    clausulas: list[dict[str, Any]]
    analises: list[dict[str, Any]]
    pontuacao_risco: int
    veredito: str
    aprovado_humano: bool
    revisor_humano: str
    erro: str
    etapas: list[str]
    relatorio_md: str
    relatorio_json: dict[str, Any]


def _clausula_de_dict(dados: dict[str, Any]) -> Clausula:
    return Clausula(
        numero=int(dados.get("numero", 0)),
        titulo=str(dados.get("titulo", "")),
        texto=str(dados.get("texto", "")),
    )


def _achado_de_dict(dados: dict[str, Any]) -> Achado:
    return Achado(
        regra_id=str(dados.get("regra_id", "")),
        titulo=str(dados.get("titulo", "")),
        risco=NivelRisco(str(dados.get("risco", "baixo"))),
        base_legal=str(dados.get("base_legal", "")),
        explicacao=str(dados.get("explicacao", "")),
        recomendacao=str(dados.get("recomendacao", "")),
        trecho=str(dados.get("trecho", "")),
        origem=str(dados.get("origem", "regras")),
    )


def _achado_para_dict(achado: Achado) -> dict[str, Any]:
    return {
        "regra_id": achado.regra_id,
        "titulo": achado.titulo,
        "risco": achado.risco.value,
        "base_legal": achado.base_legal,
        "explicacao": achado.explicacao,
        "recomendacao": achado.recomendacao,
        "trecho": achado.trecho,
        "origem": achado.origem,
    }


def _calcular_veredito(pontuacao: int, tem_critico: bool) -> str:
    if tem_critico or pontuacao >= 6:
        return "Risco alto — não assinar sem orientação jurídica."
    if pontuacao >= 3:
        return "Riscos relevantes — negociar as cláusulas sinalizadas antes de assinar."
    if pontuacao >= 1:
        return "Riscos baixos — revisar os pontos sinalizados antes de assinar."
    return "Sem riscos relevantes detectados nas cláusulas analisadas."


def _registrar_etapa(estado: EstadoRevisao, etapa: str) -> list[str]:
    return [*estado.get("etapas", []), etapa]


class GrafoRevisao:
    """Encapsula o grafo compilado e o checkpointer."""

    def __init__(self, provedor: ProvedorLLM | None = None) -> None:
        self.provedor = provedor or ProvedorLLM()
        self.checkpointer = MemorySaver()
        self.grafo = self._construir()

    def _construir(self) -> Any:
        grafo: StateGraph = StateGraph(EstadoRevisao)
        grafo.add_node("ingestao", self._no_ingestao)
        grafo.add_node("segmentacao", self._no_segmentacao)
        grafo.add_node("analise", self._no_analise)
        grafo.add_node("checkpoint_humano", self._no_checkpoint)
        grafo.add_node("relatorio", self._no_relatorio)
        grafo.set_entry_point("ingestao")
        grafo.add_edge("ingestao", "segmentacao")
        grafo.add_edge("segmentacao", "analise")
        grafo.add_edge("analise", "checkpoint_humano")
        grafo.add_conditional_edges(
            "checkpoint_humano",
            self._decidir_checkpoint,
            {"relatorio": "relatorio", "rejeitado": END},
        )
        grafo.add_edge("relatorio", END)
        return grafo.compile(checkpointer=self.checkpointer)

    # -- nós -----------------------------------------------------------
    # O parâmetro dos nós se chama 'state' (não 'estado'): é o nome do
    # protocolo _Node do LangGraph e o mypy reprova outro nome.
    def _no_ingestao(self, state: EstadoRevisao) -> EstadoRevisao:
        try:
            texto = validar_texto(state.get("texto", ""))
        except EntradaInvalida as erro:
            return {"erro": str(erro), "etapas": _registrar_etapa(state, "ingestao:rejeitada")}
        titulo = "Contrato sem título"
        primeira_linha = texto.strip().split("\n", 1)[0].strip()
        if primeira_linha and len(primeira_linha) <= 120:
            titulo = primeira_linha
        return {
            "texto": texto,
            "titulo_contrato": titulo,
            "erro": "",
            "etapas": _registrar_etapa(state, "ingestao"),
        }

    def _no_segmentacao(self, state: EstadoRevisao) -> EstadoRevisao:
        if state.get("erro"):
            return {"etapas": _registrar_etapa(state, "segmentacao:pulada")}
        try:
            clausulas = segmentar(state["texto"])
        except EntradaInvalida as erro:
            return {"erro": str(erro), "etapas": _registrar_etapa(state, "segmentacao:rejeitada")}
        return {
            "clausulas": [
                {"numero": c.numero, "titulo": c.titulo, "texto": c.texto} for c in clausulas
            ],
            "etapas": _registrar_etapa(state, "segmentacao"),
        }

    def _no_analise(self, state: EstadoRevisao) -> EstadoRevisao:
        if state.get("erro"):
            return {"etapas": _registrar_etapa(state, "analise:pulada")}
        analises: list[dict[str, Any]] = []
        pontuacao = 0
        for dados in state.get("clausulas", []):
            clausula = _clausula_de_dict(dados)
            achados = analisar_com_llm(clausula, self.provedor)
            for achado in achados:
                pontuacao += achado.risco.peso
            analises.append(
                {
                    "clausula": dados,
                    "achados": [_achado_para_dict(a) for a in achados],
                    "risco": max(
                        (a.risco for a in achados),
                        key=lambda r: r.peso,
                        default=NivelRisco.BAIXO,
                    ).value,
                }
            )
        return {
            "analises": analises,
            # A pontuação é calculada aqui (antes do checkpoint), para
            # que o estado interrompido já a contenha: o nó do checkpoint
            # é reexecutado na retomada e suas atualizações da primeira
            # execução são descartadas pelo LangGraph.
            "pontuacao_risco": pontuacao,
            "etapas": _registrar_etapa(state, "analise"),
        }

    def _no_checkpoint(self, state: EstadoRevisao) -> EstadoRevisao:
        if state.get("erro"):
            return {"etapas": _registrar_etapa(state, "checkpoint:pulado")}
        pontuacao = int(state.get("pontuacao_risco", 0))
        # O interrupt pausa o grafo AQUI: nada além deste ponto executa
        # sem a decisão humana. O valor de retorno de interrupt() é a
        # decisão enviada na retomada (Command(resume=...)). As
        # atualizações deste nó na primeira execução são descartadas pelo
        # LangGraph — por isso a pontuação já vem do nó de análise.
        decisao = interrupt(
            {
                "mensagem": "Revisão pronta para o checkpoint humano.",
                "total_clausulas": len(state.get("clausulas", [])),
                "total_achados": sum(len(a.get("achados", [])) for a in state.get("analises", [])),
                "pontuacao_risco": pontuacao,
            }
        )
        if not isinstance(decisao, dict):
            decisao = {}
        aprovado = bool(decisao.get("aprovado", False))
        revisor = str(decisao.get("revisor", "")).strip()[:120]
        return {
            "aprovado_humano": aprovado,
            "revisor_humano": revisor,
            "etapas": _registrar_etapa(state, "checkpoint_humano"),
        }

    def _decidir_checkpoint(self, state: EstadoRevisao) -> Literal["relatorio", "rejeitado"]:
        if state.get("erro"):
            return "rejeitado"
        return "relatorio" if state.get("aprovado_humano") else "rejeitado"

    def _no_relatorio(self, state: EstadoRevisao) -> EstadoRevisao:
        analises = [
            AnaliseClausula(
                clausula=_clausula_de_dict(a["clausula"]),
                achados=[_achado_de_dict(d) for d in a.get("achados", [])],
            )
            for a in state.get("analises", [])
        ]
        tem_critico = any(
            achado.risco is NivelRisco.CRITICO for analise in analises for achado in analise.achados
        )
        pontuacao = int(state.get("pontuacao_risco", 0))
        veredito = _calcular_veredito(pontuacao, tem_critico)
        relatorio = Relatorio(
            titulo_contrato=state.get("titulo_contrato", "Contrato sem título"),
            total_clausulas=len(analises),
            analises=analises,
            veredito=veredito,
            pontuacao_risco=pontuacao,
            aprovado_humano=True,
            revisor_humano=state.get("revisor_humano", ""),
        )
        from .relatorio import para_json, para_markdown

        return {
            "veredito": veredito,
            "relatorio_md": para_markdown(relatorio),
            "relatorio_json": para_json(relatorio),
            "etapas": _registrar_etapa(state, "relatorio"),
        }

    # -- API pública ----------------------------------------------------
    def iniciar(self, texto: str, thread_id: str | None = None) -> tuple[dict[str, Any], str]:
        """Roda o grafo até o checkpoint humano. Devolve (estado, thread_id)."""
        thread_id = thread_id or str(uuid.uuid4())
        config = {"configurable": {"thread_id": thread_id}}
        estado = self.grafo.invoke({"texto": texto}, config=config)
        return estado, thread_id

    def retomar(self, thread_id: str, aprovado: bool, revisor: str = "") -> dict[str, Any]:
        """Retoma o grafo após o checkpoint com a decisão humana."""
        config = {"configurable": {"thread_id": thread_id}}
        return self.grafo.invoke(
            Command(resume={"aprovado": aprovado, "revisor": revisor}),
            config=config,
        )

    def estado_atual(self, thread_id: str) -> dict[str, Any]:
        config = {"configurable": {"thread_id": thread_id}}
        snapshot = self.grafo.get_state(config)
        return dict(snapshot.values)


def revisar_contrato(
    texto: str,
    provedor: ProvedorLLM | None = None,
    aprovar: bool = True,
    revisor: str = "revisor-humano",
) -> Relatorio:
    """Atalho síncrono: roda o grafo, passa pelo checkpoint e devolve o relatório.

    O checkpoint continua existindo: a decisão humana é a aprovação
    passada aqui (``aprovar``). Para controlar o checkpoint passo a passo,
    use ``GrafoRevisao`` diretamente.
    """
    grafo = GrafoRevisao(provedor)
    _, thread_id = grafo.iniciar(texto)
    estado = grafo.retomar(thread_id, aprovado=aprovar, revisor=revisor)
    if not estado.get("relatorio_md"):
        raise RuntimeError("A revisão foi rejeitada no checkpoint humano.")
    analises = [
        AnaliseClausula(
            clausula=_clausula_de_dict(a["clausula"]),
            achados=[_achado_de_dict(d) for d in a.get("achados", [])],
        )
        for a in estado.get("analises", [])
    ]
    return Relatorio(
        titulo_contrato=estado.get("titulo_contrato", "Contrato sem título"),
        total_clausulas=len(analises),
        analises=analises,
        veredito=str(estado.get("veredito", "")),
        pontuacao_risco=int(estado.get("pontuacao_risco", 0)),
        aprovado_humano=True,
        revisor_humano=revisor,
    )


__all__ = ["GrafoRevisao", "EstadoRevisao", "revisar_contrato"]
