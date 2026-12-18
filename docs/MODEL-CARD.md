# Model card — contrato-revisor

- **Uso pretendido / fora de escopo:** conforme README; decisão sobre
  pessoa nunca é automática sem revisão humana.
- **Saída de LLM é não confiável:** validada/sanitizada antes de uso;
  prompt injection tratado na entrada e na saída (ESP-21).
- **Fallback sem IA:** o fluxo determinístico continua sem o modelo.
- **Avaliação:** métricas medidas nos testes com conjunto versionado;
  sem número inventado. Custo/latência por chamada declarados no README.
- **Base legal:** dado do usuário minimizado, sem telemetria de terceiros.
