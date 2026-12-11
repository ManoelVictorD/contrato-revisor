# Contrato Revisor — Arquitetura

## Visão geral

O Contrato Revisor é uma CLI em Python + uma demonstração web estática.
O coração é um grafo LangGraph com estados explícitos e checkpoint humano
obrigatório. Não há servidor: a CLI roda localmente e a demo roda 100% no
navegador.

```
contrato (.txt/.md)
  └─ CLI (cli.py)
       └─ GrafoRevisao (grafo.py, LangGraph + MemorySaver)
            ├─ ingestão      (validacao.py)
            ├─ segmentação   (segmentacao.py)
            ├─ análise       (regras.py + llm.py)
            ├─ checkpoint    (interrupt do LangGraph)
            └─ relatório     (relatorio.py → Markdown + JSON)
```

## Decisões de arquitetura

### 1. LangGraph com estado serializável

O estado do grafo (`EstadoRevisao`) usa só tipos serializáveis (str, int,
bool, list, dict). Cláusulas e achados trafegam como dicionários e são
convertidos para dataclasses nas bordas (`_clausula_de_dict`,
`_achado_de_dict`). Motivo: o checkpointer precisa persistir o estado
entre a interrupção e a retomada, e objetos próprios nem sempre
serializam bem.

Detalhe importante do LangGraph 1.x: quando um nó chama `interrupt()`,
as atualizações daquele nó na primeira execução são descartadas — o nó é
reexecutado na retomada. Por isso a pontuação de risco é calculada no nó
de **análise** (antes do checkpoint), não no nó do checkpoint.

### 2. Motor de regras como base, LLM como segunda opinião

A análise de cada cláusula é `analisar_com_llm()`: primeiro o motor de
regras (determinístico, 14 regras com regex + base legal), depois o LLM
(se configurado e se responder). Achados do LLM duplicados com os das
regras são descartados; achados fora do schema, sem base legal real ou
com jurisprudência são descartados. Se o LLM falhar, a análise continua
só com as regras — falha fechada, nunca falha aberta.

### 3. Checkpoint humano com `interrupt`

O nó `checkpoint_humano` chama `interrupt({...})` com um resumo (total de
cláusulas, achados, pontuação). A execução para ali. A retomada usa
`Command(resume={"aprovado": bool, "revisor": str})`. Se rejeitado, o
grafo vai para `END` sem passar pelo nó de relatório — não existe caminho
que emita veredito sem aprovação humana.

### 4. Sem jurisprudência

O projeto cita apenas artigos de lei (CDC Lei 8.078/1990, CC Lei
10.406/2002, Lei 9.307/1996). Citar decisões exigiria uma base jurídica
mantida e verificada; inventar seria desinformação (OWASP LLM09).

### 5. Demo web sem back-end e sem dependências externas

A demo (`docs/`) reimplementa o motor de regras em JavaScript (mesmos
padrões, mesma base legal) e roda tudo no navegador. Sem CDN, sem fonte
externa, sem envio de dados. O checkpoint humano existe na demo também:
o veredito só aparece depois que o usuário aprova na tela de checkpoint.

## Módulos

| Módulo | Responsabilidade |
|---|---|
| `modelos.py` | Dataclasses: `Clausula`, `Achado`, `AnaliseClausula`, `Relatorio`, `NivelRisco` |
| `validacao.py` | Validação de entrada (tamanho, controle, path traversal) |
| `segmentacao.py` | Divisão em cláusulas (CLÁUSULA / Art. / numerados) |
| `regras.py` | Catálogo de 14 regras + base legal |
| `llm.py` | Provedores (mock/ollama/genérico) + validação da saída |
| `grafo.py` | StateGraph, checkpoint, veredito, API pública |
| `relatorio.py` | Markdown + JSON |
| `cli.py` | Linha de comando |

## Fluxo de dados e segurança

- Entrada: texto colado ou arquivo `.txt`/`.md` (máx. 500 KB). Validado
  antes de qualquer uso; nome de arquivo sem path traversal.
- LLM: URL validada (só http/https, sem credencial embutida); timeout de
  60s; resposta limitada a 50 KB; chave só em variável de ambiente.
- Saída: relatório Markdown/JSON; todo texto de usuário é escapado na
  demo web antes de ir ao DOM.

## Testes

57 testes: segmentação, regras (cada regra + falsos positivos),
grafo (estados, checkpoint aprovado/rejeitado, threads isoladas),
relatório, validação, LLM (schema estrito), CLI e fuzzing do parser
(300 entradas aleatórias + 5 execuções completas do grafo).

## Limites conhecidos

- A segmentação depende de marcadores comuns (`CLÁUSULA`, `Art.`,
  parágrafos numerados). Contratos sem nenhuma marcação viram uma única
  cláusula — a análise continua funcionando, com menos granularidade.
- O motor de regras é baseado em padrões: cobre as cláusulas abusivas
  mais comuns, não todas as possíveis. É triagem, não parecer jurídico.
