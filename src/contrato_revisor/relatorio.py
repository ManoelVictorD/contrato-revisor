"""Geração do relatório final da revisão.

Dois formatos, com o mesmo conteúdo:

- Markdown (``para_markdown``): legível por humano, pronto para enviar
  ao advogado ou anexar ao processo de negociação.
- JSON (``para_json``): estruturado, para integração com outras
  ferramentas.

O relatório sempre traz o aviso de que não é aconselhamento jurídico e
que o veredito só foi emitido após a aprovação humana no checkpoint.
"""

from __future__ import annotations

import html
import json

from .modelos import NivelRisco, Relatorio

AVISO_LEGAL = (
    "Este relatório é uma ferramenta de triagem: ele sinaliza cláusulas "
    "que merecem atenção e cita a base legal correspondente. Não é "
    "aconselhamento jurídico e não substitui a revisão de um advogado. "
    "Nenhuma jurisprudência é citada aqui — apenas os artigos da lei."
)


def escapar_markdown(texto: object) -> str:
    """Escapa campo não confiável para Markdown (auditoria 14/12).

    Título do contrato, revisor e campos vindos do LLM são dado, não
    marcação: HTML, link, título, tabela e quebra de linha plantados
    não podem virar estrutura no relatório renderizado.
    """
    saida = html.escape(str(texto), quote=True)
    saida = saida.replace("\\", "\\\\")
    for caractere in ("`", "*", "_", "[", "]", "(", ")", "#", "|", "!", "~", ">"):
        saida = saida.replace(caractere, "\\" + caractere)
    return " ".join(saida.splitlines()).strip()


def para_markdown(relatorio: Relatorio) -> str:
    """Gera o relatório em Markdown."""
    linhas = [
        f"# Revisão de contrato — {escapar_markdown(relatorio.titulo_contrato)}",
        "",
        f"**Veredito:** {escapar_markdown(relatorio.veredito)}",
        "",
        f"- Cláusulas analisadas: {relatorio.total_clausulas}",
        f"- Achados: {relatorio.total_achados}",
        f"- Pontuação de risco: {relatorio.pontuacao_risco}",
    ]
    contagem = relatorio.contagem_por_risco()
    linhas.append(
        "- Por nível de risco: "
        + ", ".join(
            f"{NivelRisco(nivel).rotulo}: {quantidade}" for nivel, quantidade in contagem.items()
        )
    )
    linhas.append(
        f"- Aprovado no checkpoint humano por: {escapar_markdown(relatorio.revisor_humano) or '—'}"
    )
    linhas += ["", "## Cláusulas analisadas", ""]
    for analise in relatorio.analises:
        linhas.append(
            f"### {escapar_markdown(analise.clausula.referencia)} — risco {analise.risco.rotulo}"
        )
        linhas.append("")
        if not analise.achados:
            linhas.append("Nenhum risco detectado nesta cláusula.")
            linhas.append("")
            continue
        for achado in analise.achados:
            linhas.append(
                f"- **[{achado.risco.rotulo}] {escapar_markdown(achado.titulo)}** "
                f"({escapar_markdown(achado.regra_id)})"
            )
            linhas.append(f"  - Base legal: {escapar_markdown(achado.base_legal)}")
            linhas.append(f"  - Por quê: {escapar_markdown(achado.explicacao)}")
            linhas.append(f"  - O que fazer: {escapar_markdown(achado.recomendacao)}")
            if achado.trecho:
                linhas.append(f"  - Trecho: “{escapar_markdown(achado.trecho.strip())}”")
        linhas.append("")
    linhas += ["---", "", AVISO_LEGAL, ""]
    return "\n".join(linhas)


def para_json(relatorio: Relatorio) -> dict:
    """Gera o relatório em JSON (dicionário serializável)."""
    return {
        "titulo_contrato": relatorio.titulo_contrato,
        "veredito": relatorio.veredito,
        "pontuacao_risco": relatorio.pontuacao_risco,
        "total_clausulas": relatorio.total_clausulas,
        "total_achados": relatorio.total_achados,
        "contagem_por_risco": relatorio.contagem_por_risco(),
        "aprovado_humano": relatorio.aprovado_humano,
        "revisor_humano": relatorio.revisor_humano,
        "aviso_legal": AVISO_LEGAL,
        "clausulas": [
            {
                "numero": analise.clausula.numero,
                "titulo": analise.clausula.titulo,
                "risco": analise.risco.value,
                "achados": [
                    {
                        "regra_id": achado.regra_id,
                        "titulo": achado.titulo,
                        "risco": achado.risco.value,
                        "base_legal": achado.base_legal,
                        "explicacao": achado.explicacao,
                        "recomendacao": achado.recomendacao,
                        "trecho": achado.trecho,
                        "origem": achado.origem,
                    }
                    for achado in analise.achados
                ],
            }
            for analise in relatorio.analises
        ],
    }


def para_json_texto(relatorio: Relatorio) -> str:
    """Gera o relatório em JSON (texto, com indentação)."""
    return json.dumps(para_json(relatorio), ensure_ascii=False, indent=2)


def escapar_html(texto: str) -> str:
    """Escapa texto para exibição segura em HTML (anti-XSS na demo)."""
    return html.escape(texto, quote=True)
