"""Interface de linha de comando do Contrato Revisor.

Uso:

    contrato-revisor analisar contrato.txt
    contrato-revisor analisar contrato.txt --formato json --saida relatorio.json
    contrato-revisor analisar contrato.txt --revisor "Maria Silva"
    contrato-revisor catalogo

O checkpoint humano é obrigatório: sem a confirmação explícita do
revisor (``--aprovar`` ou resposta ``s`` no prompt), o relatório não é
emitido. Com ``--rejeitar``, a revisão para no checkpoint e nada é
emitido — o veredito nunca sai sem humano.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .grafo import GrafoRevisao
from .llm import ProvedorLLM
from .regras import catalogo_regras
from .relatorio import para_json_texto
from .validacao import EntradaInvalida, validar_nome_arquivo


def _ler_contrato(caminho: Path) -> str:
    validar_nome_arquivo(caminho.name)
    if caminho.stat().st_size > 500_000:
        raise EntradaInvalida("O arquivo excede 500 KB.")
    try:
        return caminho.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        try:
            return caminho.read_text(encoding="latin-1")
        except OSError as erro:
            raise EntradaInvalida("Não foi possível ler o arquivo.") from erro
    except OSError as erro:
        raise EntradaInvalida("Não foi possível ler o arquivo.") from erro


def _confirmar_checkpoint() -> bool:
    resposta = (
        input(
            "A revisão está pronta para o checkpoint humano.\n"
            "Aprovar a emissão do relatório? [s/N] "
        )
        .strip()
        .lower()
    )
    return resposta in ("s", "sim", "y", "yes")


def comando_analisar(args: argparse.Namespace) -> int:
    try:
        texto = _ler_contrato(Path(args.arquivo))
    except EntradaInvalida as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 2
    except OSError:
        print("Erro: arquivo não encontrado.", file=sys.stderr)
        return 2

    try:
        provedor = ProvedorLLM(args.provedor)
    except ValueError as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 2

    grafo = GrafoRevisao(provedor)
    estado, thread_id = grafo.iniciar(texto)
    if estado.get("erro"):
        print(f"Erro: {estado['erro']}", file=sys.stderr)
        return 2

    total_achados = sum(len(a.get("achados", [])) for a in estado.get("analises", []))
    print(
        f"Checkpoint humano: {len(estado.get('clausulas', []))} cláusulas, "
        f"{total_achados} achados, pontuação {estado.get('pontuacao_risco', 0)}."
    )
    if args.rejeitar:
        grafo.retomar(thread_id, aprovado=False, revisor=args.revisor)
        print("Revisão rejeitada no checkpoint humano. Nenhum relatório emitido.")
        return 3
    if args.aprovar:
        aprovado = True
    else:
        aprovado = _confirmar_checkpoint()
    estado = grafo.retomar(thread_id, aprovado=aprovado, revisor=args.revisor)
    if not aprovado or not estado.get("relatorio_md"):
        print("Revisão rejeitada no checkpoint humano. Nenhum relatório emitido.")
        return 3

    formato = args.formato
    if formato == "json":
        saida = para_json_texto(_relatorio_de_estado(estado, args.revisor))
    else:
        saida = str(estado.get("relatorio_md", ""))
    if args.saida:
        Path(args.saida).write_text(saida, encoding="utf-8")
        print(f"Relatório salvo em {args.saida}")
    else:
        print(saida)
    return 0


def _relatorio_de_estado(estado: dict, revisor: str):  # pragma: no cover - só formatação
    from .grafo import _achado_de_dict, _clausula_de_dict
    from .modelos import AnaliseClausula, Relatorio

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


def comando_catalogo(_args: argparse.Namespace) -> int:
    print(json.dumps(catalogo_regras(), ensure_ascii=False, indent=2))
    return 0


def construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="contrato-revisor",
        description="Revisão de contratos cláusula por cláusula, com checkpoint humano.",
    )
    sub = parser.add_subparsers(dest="comando", required=True)
    analisar = sub.add_parser("analisar", help="Analisa um contrato (.txt ou .md).")
    analisar.add_argument("arquivo", help="Caminho do arquivo do contrato.")
    analisar.add_argument("--formato", choices=["md", "json"], default="md")
    analisar.add_argument("--saida", help="Arquivo onde salvar o relatório.")
    analisar.add_argument("--revisor", default="revisor-humano", help="Nome do revisor humano.")
    analisar.add_argument(
        "--provedor", default=None, help="Provedor de LLM: mock, ollama ou generico."
    )
    analisar.add_argument(
        "--aprovar", action="store_true", help="Aprova o checkpoint sem perguntar."
    )
    analisar.add_argument(
        "--rejeitar", action="store_true", help="Rejeita no checkpoint (nada é emitido)."
    )
    analisar.set_defaults(funcao=comando_analisar)
    catalogo = sub.add_parser("catalogo", help="Lista as regras de detecção em JSON.")
    catalogo.set_defaults(funcao=comando_catalogo)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = construir_parser().parse_args(argv)
    return int(args.funcao(args))


if __name__ == "__main__":
    raise SystemExit(main())
