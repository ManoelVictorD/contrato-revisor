# Privacidade — Contrato Revisor

- **Telemetria de terceiros: nenhuma.** Sem analytics, pixel ou fonte
  externa rastreável na demonstração.
- **Dado local fica local.** O que a interface guarda no navegador
  (localStorage/IndexedDB, quando usa) serve só ao funcionamento no
  próprio dispositivo, com expiração e caminho de apagar/exportar na
  própria interface quando há dado do usuário.
- **Minimização:** só o campo necessário à tarefa; nada de CPF, senha
  ou dado sensível em log, URL ou armazenamento em claro.
- **Base legal e finalidade:** execução da tarefa pedida pelo usuário;
  nenhum compartilhamento com terceiros além do serviço que o próprio
  usuário configurar explicitamente.
- **Direitos:** apagar os dados locais do navegador encerra o
  tratamento local; dúvidas pelo canal do SECURITY.md.

## Registro das operações de tratamento (art. 37 da LGPD, 2026-12-26)

Quem trata é quem roda a revisão, sobre o contrato que ele mesmo
fornece. Operação: ler o texto do contrato, segmentar em cláusulas,
analisar com o motor de regras local e, só se o operador configurar,
consultar um modelo de linguagem. No modo padrão mock nenhum texto
sai da máquina; com Ollama o texto vai para o servidor local dele;
com provedor genérico configurado por ele, o trecho analisado vai
para esse provedor por HTTPS, e essa escolha é dele, registrada na
configuração. Finalidade: sinalizar cláusula de risco antes da
assinatura, com checkpoint humano. Base legal: legítimo interesse
de quem vai assinar e execução de contrato, conforme o caso dele.
Compartilhamento: só o provedor que ele configurar, nenhum outro.
Retenção: relatório e estado do grafo ficam onde ele salvar; o
checkpointer é em memória. O autor do projeto não recebe contrato
algum e não há telemetria.
