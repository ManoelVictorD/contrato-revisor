"""Modelos de dados do Contrato Revisor.

Tudo aqui é dado puro (dataclasses imutáveis onde faz sentido): nenhuma
regra de negócio vive neste módulo, só a forma dos dados que circulam
entre os nós do grafo.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum


class NivelRisco(StrEnum):
    """Nível de risco de uma cláusula analisada."""

    BAIXO = "baixo"
    MEDIO = "medio"
    ALTO = "alto"
    CRITICO = "critico"

    @property
    def rotulo(self) -> str:
        return {
            NivelRisco.BAIXO: "Baixo",
            NivelRisco.MEDIO: "Médio",
            NivelRisco.ALTO: "Alto",
            NivelRisco.CRITICO: "Crítico",
        }[self]

    @property
    def peso(self) -> int:
        """Peso numérico usado no cálculo do veredito geral."""
        return {
            NivelRisco.BAIXO: 0,
            NivelRisco.MEDIO: 1,
            NivelRisco.ALTO: 3,
            NivelRisco.CRITICO: 5,
        }[self]


@dataclass(frozen=True)
class Clausula:
    """Uma cláusula (ou parágrafo numerado) do contrato."""

    numero: int
    titulo: str
    texto: str

    @property
    def referencia(self) -> str:
        if self.numero == 0:
            return "Preâmbulo"
        titulo = f" — {self.titulo}" if self.titulo else ""
        return f"Cláusula {self.numero}{titulo}"


@dataclass(frozen=True)
class Achado:
    """Um risco detectado numa cláusula por uma regra (ou pelo LLM)."""

    regra_id: str
    titulo: str
    risco: NivelRisco
    base_legal: str
    explicacao: str
    recomendacao: str
    trecho: str = ""
    origem: str = "regras"  # "regras" ou "llm"


@dataclass
class AnaliseClausula:
    """Resultado da análise de uma única cláusula."""

    clausula: Clausula
    achados: list[Achado] = field(default_factory=list)

    @property
    def risco(self) -> NivelRisco:
        if not self.achados:
            return NivelRisco.BAIXO
        return max((a.risco for a in self.achados), key=lambda r: r.peso)


@dataclass
class Relatorio:
    """Relatório final da revisão de um contrato."""

    titulo_contrato: str
    total_clausulas: int
    analises: list[AnaliseClausula]
    veredito: str
    pontuacao_risco: int
    aprovado_humano: bool
    revisor_humano: str = ""
    observacoes: str = ""

    def contagem_por_risco(self) -> dict[str, int]:
        contagem = {nivel.value: 0 for nivel in NivelRisco}
        for analise in self.analises:
            contagem[analise.risco.value] += 1
        return contagem

    @property
    def total_achados(self) -> int:
        return sum(len(a.achados) for a in self.analises)
