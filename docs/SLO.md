# SLO e recuperação — Contrato Revisor

- **Objetivo:** demonstração/serviço disponível e íntegro; orçamento
  de erro mensal de 1% das verificações de uptime (quando há uptime).
- **Detecção:** workflow de uptime/console do CI; falha abre alerta e
  só fecha com recuperação verificada, nunca por silêncio.
- **Recuperação:** rollback pela release anterior (docs/ROLLBACK.md);
  dado local do usuário não é tocado pela recuperação.
- **Revisão:** SLO e orçamento revistos a cada rotação de especialistas.

## Orçamento de erro e consequência (ESP-10, 2026-12-26)

Aqui não há serviço hospedado: o SLO é da ferramenta na mão de quem
vai assinar. Alvo: 99% das execuções com contrato legível terminam
em relatório depois do checkpoint humano, em janela móvel de 30
dias de uso registrado pelo operador, e nenhuma revisão termina sem
a decisão humana registrada. Orçamento: 1% das execuções da janela.
Estourado, param regra nova, provedor novo e mudança de veredito:
só entra correção urgente nomeada pelo mantenedor (cláusula abusiva
conhecida que passa sem achado, relatório emitido sem checkpoint) e
correção de segurança, até a janela voltar ao alvo. Quem declara e
libera é o mantenedor. Relatório sem checkpoint humano não consome
orçamento: é incidente, porque quebra a promessa central do produto.
