"""Validação de entrada (baseline A9/A10).

Toda entrada externa — texto colado, arquivo enviado, variável de
ambiente — passa por aqui antes de qualquer uso. O contrato é dado não
confiável: pode ser enorme, vazio, com caracteres de controle ou com
codificação estranha. A validação nunca quebra: ou devolve texto limpo,
ou levanta ``ValueError`` com mensagem genérica (sem vazar detalhe
interno — baseline A8).
"""

from __future__ import annotations

# 500 KB de texto: suficiente para qualquer contrato de PME e pequeno o
# bastante para impedir abuso de memória (baseline A20).
TAMANHO_MAXIMO_TEXTO = 500_000
# Uma cláusula com mais de 20 mil caracteres provavelmente é texto
# colado sem quebra de linha; a segmentação degrada com graça.
TAMANHO_MAXIMO_CLAUSULA = 20_000
MAXIMO_CLAUSULAS = 500
# Teto global de chamadas pagas ao LLM por análise (auditoria 14/12):
# mesmo com 500 cláusulas, no máximo 100 vão ao provedor; o resto fica
# só com o motor de regras, com aviso no achado (nunca custo sem limite).
MAXIMO_CHAMADAS_LLM = 100
# Caracteres da cláusula enviados ao LLM por chamada (truncamento sinalizado).
MAXIMO_CARACTERES_LLM = 8_000


class EntradaInvalida(ValueError):
    """Entrada rejeitada pela validação (mensagem segura para o usuário)."""


def validar_texto(texto: object) -> str:
    """Valida e limpa o texto de um contrato.

    Levanta ``EntradaInvalida`` quando o texto é vazio, não é texto ou
    excede o tamanho máximo. Remove caracteres de controle invisíveis
    (exceto quebra de linha e tabulação) que poderiam confundir a
    segmentação ou vazar para o relatório.
    """
    if texto is None:
        raise EntradaInvalida("Nenhum texto de contrato foi informado.")
    if not isinstance(texto, str):
        raise EntradaInvalida("O contrato precisa ser texto.")
    if not texto.strip():
        raise EntradaInvalida("O contrato está vazio.")
    if len(texto) > TAMANHO_MAXIMO_TEXTO:
        raise EntradaInvalida(
            f"O contrato excede o tamanho máximo de {TAMANHO_MAXIMO_TEXTO} caracteres."
        )
    limpo = "".join(
        caractere for caractere in texto if caractere in ("\n", "\t") or ord(caractere) >= 32
    )
    return limpo


def validar_nome_arquivo(nome: str) -> str:
    """Valida o nome de um arquivo de contrato enviado (anti path traversal)."""
    if not nome or not isinstance(nome, str):
        raise EntradaInvalida("Nome de arquivo inválido.")
    base = nome.replace("\\", "/").rsplit("/", 1)[-1]
    if base in ("", ".", "..") or "/" in base or "\x00" in base:
        raise EntradaInvalida("Nome de arquivo inválido.")
    if not base.lower().endswith((".txt", ".md")):
        raise EntradaInvalida("O arquivo precisa ser .txt ou .md.")
    return base
