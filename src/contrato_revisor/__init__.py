"""Contrato Revisor — revisão de contratos cláusula por cláusula com agentes.

Fluxo (LangGraph, com estados explícitos e checkpoint humano obrigatório):

    ingestão → segmentação → análise → checkpoint humano → relatório

Nada aqui é aconselhamento jurídico: o relatório sinaliza riscos e cita a
base legal (CDC e Código Civil), para que um humano decida antes de assinar.
"""

from __future__ import annotations

__version__ = "1.0.0"
__all__ = ["__version__"]
