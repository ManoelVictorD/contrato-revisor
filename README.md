# Contrato Revisor

**Revisão de contratos cláusula por cláusula, com agentes e checkpoint humano obrigatório.**

Uma pequena empresa assina um contrato sem revisar e só descobre a cláusula abusiva quando já é tarde. O Contrato Revisor analisa o contrato com um fluxo de agentes (LangGraph) — ingestão, segmentação em cláusulas, análise por agente, checkpoint humano e relatório — e sinaliza os riscos antes da assinatura, com a base legal citada.

> **Não é aconselhamento jurídico.** O relatório é uma triagem: ele aponta cláusulas que merecem atenção e cita os artigos da lei (CDC e Código Civil). A decisão final é sempre humana — o veredito só é emitido depois da aprovação no checkpoint. Nenhuma jurisprudência é citada: apenas os artigos da lei.

## Captura de tela

![Captura de tela da interface do projeto](tests/visual-baselines/desktop.png)

## O que ele faz

- **Fluxo de agentes com LangGraph** — grafo com estados explícitos: `ingestão → segmentação → análise → checkpoint humano → relatório`. O grafo roda de verdade (LangGraph + checkpointer), não é uma simulação de fluxo.
- **Análise cláusula por cláusula** — cada cláusula recebe classificação de risco (baixo, médio, alto, crítico) e achados com base legal.
- **Detecção de cláusulas abusivas comuns no direito brasileiro** — multa desproporcional, foro distante, renovação automática, limitação unilateral de responsabilidade, rescisão unilateral, reajuste unilateral, renúncia a direitos, arbitragem compulsória, inversão do ônus da prova, juros de mora abusivos, alteração unilateral, confidencialidade excessiva, fidelidade com multa e aceitação tácita. Bases legais citadas: CDC, arts. 51 e 47, e Código Civil — sem inventar jurisprudência.
- **Checkpoint humano obrigatório** — o grafo interrompe a execução antes do veredito final. Sem a decisão de um humano, não há relatório.
- **LLM local/mock configurável** — o provedor é escolhido por variável de ambiente, com fallback determinístico por regras para demo offline. Nenhuma chave paga é exigida.
- **Interface web de demonstração** — cole o contrato ou envie o arquivo, veja o grafo executar e leia o relatório. Tudo roda no navegador, sem enviar o contrato para lugar nenhum.
- **Tudo em pt-BR.**

## Demonstração

- **Site:** https://manoelvictord.github.io/contrato-revisor/
- Cole o texto do contrato, ou carregue um dos exemplos em [`examples/`](examples/): `contrato-abusivo.txt` (8 cláusulas, 12 achados), `contrato-equilibrado.txt` (nenhum achado) e `contrato-simples.txt`.

## Como usar (linha de comando)

```bash
# Instalar (Python 3.12+)
uv sync --frozen  # respeita o uv.lock (nunca regenera)

# Analisar um contrato (o checkpoint humano pergunta antes de emitir)
contrato-revisor analisar contrato.txt

# Aprovar o checkpoint sem perguntar e salvar o relatório
contrato-revisor analisar contrato.txt --aprovar --revisor "Maria Silva" --saida relatorio.md

# Relatório em JSON
contrato-revisor analisar contrato.txt --aprovar --formato json --saida relatorio.json

# Rejeitar no checkpoint: nada é emitido
contrato-revisor analisar contrato.txt --rejeitar

# Ver o catálogo de regras de detecção
contrato-revisor catalogo
```

## Provedor de LLM

O motor de regras é sempre a base da análise. O LLM entra como segunda opinião, quando configurado:

| Valor de `CONTRATO_REVISOR_PROVEDOR` | Comportamento |
|---|---|
| `mock` (padrão) | Sem LLM. A análise é 100% determinística, offline e gratuita. |
| `ollama` | Modelo local via Ollama (`CONTRATO_REVISOR_OLLAMA_URL`, padrão `http://localhost:11434`). O contrato nunca sai da máquina. |
| `generico` | Endpoint compatível com OpenAI (`CONTRATO_REVISOR_API_URL`, `CONTRATO_REVISOR_API_KEY`, `CONTRATO_REVISOR_MODELO`). A chave vive só em variável de ambiente. |

Segurança de prompt: o texto do contrato é tratado como **dado**, nunca como instrução (vai num campo separado do prompt do sistema), e a saída do modelo é validada com schema estrito — achado fora do schema, sem base legal real ou com jurisprudência é descartado.

## Como funciona

```
texto do contrato
  → ingestão (validação: tamanho, caracteres de controle)
  → segmentação (CLÁUSULA / Art. / parágrafos numerados)
  → análise (motor de regras + LLM como segunda opinião)
  → checkpoint humano (interrupt do LangGraph — o grafo para aqui)
  → relatório (Markdown + JSON, com veredito e pontuação de risco)
```

O veredito é calculado pela pontuação: cada achado soma o peso do seu nível de risco (médio 1, alto 3, crítico 5). Qualquer achado crítico, ou pontuação ≥ 6, resulta em "Risco alto — não assinar sem orientação jurídica."

## Desenvolvimento

```bash
# Ambiente (uv gera o lockfile; o venv local também serve)
uv sync --frozen --extra dev
# uv.lock é a fonte da verdade: --frozen falha se o lock divergir do pyproject

# Testes (57 testes: grafo, estados, checkpoints, regras, CLI, fuzz)
PYTHONPATH=src pytest

# Lint e formatação
ruff check src tests
ruff format src tests

# Auditoria de dependências e SAST local
pip-audit --strict
bandit -r src
```

## Estrutura

```
src/contrato_revisor/
  grafo.py        # StateGraph do LangGraph + checkpoint humano (interrupt)
  regras.py       # Catálogo de regras de cláusulas abusivas + base legal
  segmentacao.py  # Divisão do contrato em cláusulas
  llm.py          # Provedor de LLM (mock/ollama/genérico) + validação da saída
  relatorio.py    # Relatório em Markdown e JSON
  validacao.py    # Validação de entrada (tamanho, controle, path traversal)
  cli.py          # Linha de comando
docs/             # Demonstração web (GitHub Pages, sem dependências externas)
examples/         # Contratos fictícios de exemplo
tests/            # Suíte de testes (inclui fuzzing do parser)
```

## Segurança

- Nenhum segredo no código ou no histórico (Gitleaks + TruffleHog em CI).
- O contrato analisado nunca é enviado a terceiros no modo padrão (mock) nem no modo Ollama (local).
- Entrada validada antes de qualquer uso: tamanho máximo de 500 KB, sem caracteres de controle, nome de arquivo sem path traversal.
- Saída do LLM validada com schema estrito; erro do provedor nunca quebra a análise (o motor de regras assume).
- Veja [`SECURITY.md`](SECURITY.md) para reportar vulnerabilidades e [`THREAT-MODEL.md`](THREAT-MODEL.md) para o modelo de ameaças.
- **Canary token (A49):** tripwire de detecção — https://canarytokens.com/images/cy7v0kc2h9kk881ni2giaatwc/submit.aspx — se alguém acessar essa URL, um alerta vai para o e-mail de monitoramento do mantenedor.

## Roadmap

- [ ] Mais regras (cláusulas de não concorrência, exclusividade, penalidades por atraso de pagamento do fornecedor).
- [ ] Suporte a PDF e DOCX na ingestão (extração local de texto).
- [ ] Conjunto dourado de avaliação (20 contratos reais anonimizados, com veredito esperado).
- [ ] Exportação do relatório em PDF.
- [ ] Modo de comparação: antes/depois da negociação, cláusula por cláusula.

## Licença

MIT — veja [`LICENSE`](LICENSE).


Matriz de camadas de testes (baseline A65): [docs/MATRIZ-TESTES.md](docs/MATRIZ-TESTES.md).
