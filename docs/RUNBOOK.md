# Runbook de operação: Contrato Revisor

Procedimento de operação derivado do README, dos workflows em
`.github/workflows/` e de `docs/ROLLBACK.md` e `docs/SLO.md` deste
repositório. Sem endpoint, contato ou etapa inventados: o que não
existe aqui não está neste roteiro.

## Escopo

Revisão de contratos cláusula por cláusula com fluxo de agentes (LangGraph), classificação de risco com base legal citada e checkpoint humano obrigatório antes do veredito. Não é aconselhamento jurídico: é triagem, e a decisão final é sempre humana, conforme o README.

## Subida local

- Instalação com Python 3.12+: `uv sync --frozen`, respeitando o
  `uv.lock` sem regenerar.
- Uso: `contrato-revisor analisar contrato.txt` pergunta no checkpoint
  humano antes de emitir; `--aprovar --revisor "Maria Silva" --saida
  relatorio.md` salva o relatório e `--rejeitar` não emite nada.
  `contrato-revisor catalogo` lista as regras de detecção.
- Testes: `uv sync --frozen --extra dev` e `PYTHONPATH=src pytest`.

## Publicação

- Push na `main` com mudança em `docs/**` dispara
  `.github/workflows/pages.yml`, que publica a pasta `docs/` em
  https://manoelvictord.github.io/contrato-revisor/ .
- Release sai por tag no padrão `v*.*.*`, pelo workflow `release.yml`.
  A análise roda na máquina de quem usa ou no navegador da demo, sem
  enviar o contrato para servidor deste projeto.

## Saúde e verificação

- `uptime.yml` roda de hora em hora contra o site publicado, confere
  a CSP e o `.well-known/security.txt` e abre uma única issue de
  alerta em falha; `docs/SLO.md` fixa orçamento de erro mensal de 1%
  das verificações de uptime.
- O provedor padrão é `mock`, determinístico e offline; com `ollama`,
  o modelo local responde em `http://localhost:11434` e o contrato
  continua sem sair da máquina.

## Incidente

- Achado errado ou base legal citada de forma incorreta pode induzir assinatura indevida: reproduza com um dos exemplos de `examples/` ou com texto sem dado pessoal, corrija a regra com teste e republique. Nunca peça o contrato real do usuário para diagnóstico e nunca emita veredito sem o checkpoint humano.
- Registre o que foi observado, o commit em produção e o horário
  antes de corrigir; correção entra pelo fluxo normal, com CI verde,
  nunca por edição direta no artefato publicado.
- Vulnerabilidade ou segredo exposto nunca vai para issue pública:
  siga o canal privado de `SECURITY.md` e o roteiro de
  `INCIDENT-RESPONSE.md` quando ele existir na raiz.

## Rollback

- Identifique a última release ou tag boa em GitHub Releases.
- Restaure o artefato dela (no Pages, redeploy do commit da tag; em
  serviço ou binário, a imagem ou o instalador da release), sem tocar
  dado do usuário, conforme `docs/ROLLBACK.md`.
- Verifique depois da restauração: página ou serviço abrindo, console
  limpo e suíte verde no commit restaurado.
- Registre causa e correção no `CHANGELOG.md` antes de nova release.

## Contatos e papéis

- Mantenedor: conta `ManoelVictorD` no GitHub, dona deste repositório.
- Dúvida de uso e bug: templates de issue do repositório, sem dado
  pessoal nem segredo, conforme `SUPPORT.md`.
- Segurança: somente o relato privado descrito em `SECURITY.md`.
- Não há plantão, telefone nem e-mail de suporte publicados neste
  repositório; não prometa prazo de resposta que não esteja em
  `SUPPORT.md` ou `docs/SLO.md`.
