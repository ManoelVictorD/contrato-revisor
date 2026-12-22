# Política de Segurança — Contrato Revisor

## Como reportar uma vulnerabilidade

**Não abra uma issue pública** para reportar uma falha de segurança.

Use o **reporte privado de vulnerabilidades do GitHub** (aba Security → "Report a vulnerability") ou envie um e-mail para **victorduarterabelo@gmail.com** com o assunto `[SEGURANÇA] contrato-revisor`.

Inclua: descrição da falha, passos para reproduzir, impacto estimado e, se tiver, uma sugestão de correção.

**Prazo de resposta:** até 5 dias úteis para o primeiro retorno; correção de falha crítica em até 24h após a confirmação.

## O que este projeto faz com os seus dados

- **O contrato analisado não sai da sua máquina** no modo padrão (`mock`) e no modo Ollama (modelo local). No modo `generico`, o texto é enviado apenas ao endpoint configurado por você, na variável de ambiente — nunca a um endpoint padrão.
- **Nenhum dado é coletado, armazenado ou enviado** pela demonstração web: a análise roda 100% no navegador.
- **Nenhum segredo** (chave de API, token) é armazenado no repositório. Chaves de provedor vivem só em variáveis de ambiente.
- **Logs** nunca contêm conteúdo de contrato, chave ou dado pessoal.

## Controles de segurança aplicados

- Gitleaks (histórico completo) + TruffleHog com verificação de validade em CI; secret scanning e push protection habilitados no GitHub.
- Auditoria de dependências (`pip-audit`) bloqueante em CI; Dependabot alerts + security updates; dependency review em PRs.
- SAST: CodeQL (`security-extended`) + Semgrep, com envio de SARIF ao code scanning.
- Actions fixadas por SHA + `actions.lock` verificado em CI; zizmor no CI.
- DAST (OWASP ZAP) semanal contra o site publicado; Socket Firewall na instalação de dependências.
- Branch protection no `main` exigindo os checks do CI, sem exigir pull request.
- Validação de entrada em toda fronteira (tamanho máximo, caracteres de controle, path traversal) e saída do LLM validada com schema estrito.

Veja [`THREAT-MODEL.md`](THREAT-MODEL.md) para o modelo de ameaças completo.

## Versões suportadas

| Versão | Suporte de segurança |
|---|---|
| 1.0.x (atual: 1.0.0, tag v1.0.0) | Sim, correções de segurança |
| anteriores a 1.0 | Não |

## Release imutável

- Tag publicada nunca é movida, reescrita ou reutilizada. Correção sai
  sempre em versão nova, com incremento de patch no SemVer.
- Artefato de release nunca é substituído: o workflow de release falha
  se a release da tag já existir, sem sobrescrever arquivo publicado.
- Cada release publica SBOM SPDX, arquivo `SHA256SUMS` com o checksum
  SHA-256 dos artefatos e atestação de proveniência do build. Confira o
  checksum antes de usar qualquer artefato baixado.
