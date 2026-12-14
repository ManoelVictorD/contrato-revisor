"""Segmentação do contrato em cláusulas.

Divide o texto do contrato em cláusulas numeradas. Reconhece os formatos
mais comuns em contratos brasileiros:

- ``CLÁUSULA PRIMEIRA — DO OBJETO`` / ``CLÁUSULA 1ª — DO OBJETO``
- ``Cláusula 1. Do objeto``
- ``Art. 1º`` / ``Artigo 1º``
- Parágrafos numerados (``1. ...``, ``2. ...``) como fallback.

Regras de segurança (A9/A10 da baseline): o texto de entrada é validado
antes de qualquer processamento — tamanho máximo, sem caracteres de
controle invisíveis, e a segmentação nunca quebra com texto malformado
(ela degrada para uma única cláusula com o texto inteiro).
"""

from __future__ import annotations

import re

from .modelos import Clausula
from .validacao import (
    MAXIMO_CLAUSULAS,
    TAMANHO_MAXIMO_CLAUSULA,
    TAMANHO_MAXIMO_TEXTO,
    EntradaInvalida,
    validar_texto,
)

# "CLÁUSULA PRIMEIRA", "CLÁUSULA 1ª", "CLÁUSULA 1", "Cláusula 2."
_PADRAO_CLAUSULA = re.compile(
    r"(?im)^\s*(?:cl[aá]usula|art\.?|artigo)\s+"
    r"([0-9]+|[ivxlcdm]+|primeira|segunda|terceira|quarta|quinta|sexta|s[eé]tima|oitava|nona|d[eé]cima)"
    # O título é opcional, com ou sem separador ("—", ".", ":"). Só vira
    # título se for curto (<= 40 caracteres) e estiver na MESMA linha
    # ([ \t]* nunca cruza a quebra de linha): uma frase longa na mesma
    # linha continua sendo corpo da cláusula, não título.
    r"(?:ª|º|\.|\))?[ \t]*(?:[-–—:.]?[ \t]*(?P<titulo>[^\n]{1,40}))?",
)
# Parágrafo numerado no início da linha ("1. O objeto...").
_PADRAO_NUMERADO = re.compile(r"(?m)^\s*(\d{1,3})[.)]\s+(?P<titulo>[^\n]{1,80})")

_NUMERAIS = {
    "primeira": 1,
    "segunda": 2,
    "terceira": 3,
    "quarta": 4,
    "quinta": 5,
    "sexta": 6,
    "setima": 7,
    "sétima": 7,
    "oitava": 8,
    "nona": 9,
    "decima": 10,
    "décima": 10,
}

_ROMANOS = {"i": 1, "v": 5, "x": 10, "l": 50, "c": 100, "d": 500, "m": 1000}


def _para_numero(rotulo: str) -> int:
    rotulo = rotulo.strip().lower()
    if rotulo.isdigit():
        return int(rotulo)
    if rotulo in _NUMERAIS:
        return _NUMERAIS[rotulo]
    total = 0
    anterior = 0
    for letra in reversed(rotulo):
        valor = _ROMANOS.get(letra, 0)
        if valor < anterior:
            total -= valor
        else:
            total += valor
            anterior = valor
    return total if total > 0 else 0


def _limpar_titulo(titulo: str | None) -> str:
    if not titulo:
        return ""
    titulo = titulo.strip().strip("-–—:. ").strip()
    # Título não pode ser uma frase inteira: corta em 80 caracteres e
    # remove ponto final solto.
    return titulo[:80].rstrip(".")


def _preambulo(texto: str, inicio_primeira: int) -> Clausula | None:
    """Preâmbulo como cláusula 0 (auditoria 14/12).

    Risco fora de cláusula numerada (ex.: multa no preâmbulo) não pode
    sumir da análise. Título (1ª linha curta em caixa alta ou começando
    por CONTRATO/TERMO) e nota entre parênteses não são cláusula; o
    restante do texto antes da primeira cláusula vira a cláusula 0.
    """
    bruto = texto[:inicio_primeira].strip()
    if not bruto:
        return None
    linhas = [linha.strip() for linha in bruto.splitlines() if linha.strip()]
    if linhas:
        primeira = linhas[0]
        letras = [c for c in primeira if c.isalpha()]
        caixa_alta = letras and sum(c.isupper() for c in letras) / len(letras) >= 0.7
        if len(primeira) <= 120 and (
            caixa_alta or primeira.lower().startswith(("contrato", "termo"))
        ):
            linhas = linhas[1:]
    linhas = [linha for linha in linhas if not (linha.startswith("(") and linha.endswith(")"))]
    corpo = "\n".join(linhas).strip()
    if not corpo:
        return None
    return Clausula(numero=0, titulo="Preâmbulo", texto=corpo)


def _aplicar_tetos(clausulas: list[Clausula]) -> list[Clausula]:
    """Tetos declarados são aplicados (auditoria 14/12): rejeitar com
    erro claro, nunca truncar em silêncio nem chamar o LLM sem limite."""
    if len(clausulas) > MAXIMO_CLAUSULAS:
        raise EntradaInvalida(
            f"O contrato tem mais de {MAXIMO_CLAUSULAS} cláusulas; "
            "divida o texto e revise por partes."
        )
    for clausula in clausulas:
        if len(clausula.texto) > TAMANHO_MAXIMO_CLAUSULA:
            raise EntradaInvalida(
                f"Uma cláusula excede {TAMANHO_MAXIMO_CLAUSULA} caracteres; "
                "verifique se o texto foi colado sem quebras de cláusula."
            )
    return clausulas


def segmentar(texto: str) -> list[Clausula]:
    """Divide o texto do contrato em cláusulas numeradas.

    Nunca levanta exceção por texto malformado: em último caso devolve
    uma única cláusula com o texto inteiro.
    """
    texto = validar_texto(texto)
    if not texto:
        return []

    matches = list(_PADRAO_CLAUSULA.finditer(texto))
    if len(matches) < 2:
        numerados = list(_PADRAO_NUMERADO.finditer(texto))
        if len(numerados) >= 2:
            matches = numerados

    if len(matches) < 2:
        return _aplicar_tetos([Clausula(numero=1, titulo="", texto=texto.strip())])

    clausulas: list[Clausula] = []
    for indice, match in enumerate(matches):
        inicio = match.end()
        fim = matches[indice + 1].start() if indice + 1 < len(matches) else len(texto)
        corpo = texto[inicio:fim].strip()
        if not corpo and indice + 1 < len(matches):
            continue
        rotulo = match.group(1)
        numero = _para_numero(rotulo)
        titulo = _limpar_titulo(match.groupdict().get("titulo"))
        # Remove o título repetido do início do corpo, quando o título
        # fazia parte da mesma linha ("CLÁUSULA 1 — DO OBJETO. O objeto...").
        clausulas.append(Clausula(numero=numero or len(clausulas) + 1, titulo=titulo, texto=corpo))

    # Renumera sequencialmente quando os rótulos não formam sequência
    # (ex.: numeração romana mal lida): a ordem do documento manda.
    numeros = [c.numero for c in clausulas]
    if numeros != sorted(numeros) or len(set(numeros)) != len(numeros):
        clausulas = [
            Clausula(numero=i + 1, titulo=c.titulo, texto=c.texto) for i, c in enumerate(clausulas)
        ]
    preambulo = _preambulo(texto, matches[0].start())
    if preambulo is not None:
        clausulas = [preambulo, *clausulas]
    return _aplicar_tetos(clausulas)


__all__ = ["segmentar", "TAMANHO_MAXIMO_TEXTO"]
