# Produto: Contrato Revisor



## Persona
Quem sente a dor que este projeto resolve, no contexto de uso real
descrito no README. Sem persona inventada além do uso documentado.

## Métrica de sucesso
A tarefa principal conclui sem erro e sem vazamento: suíte verde,
console limpo, demonstração abrindo e fluxo principal executável de
ponta a ponta por um usuário novo seguindo o "Como usar".

## Critérios de aceite
- Fluxo principal funciona como documentado, com estados de erro claros.
- Nenhum dado sai do dispositivo/serviço sem necessidade declarada
  (ver PRIVACY.md quando aplicável).
- Acessível por teclado, com foco visível e movimento reduzido.
- Regressão coberta por teste automatizado no CI.

## Árvore de oportunidade e solução (OST, A131)

North Star registrada nesta seção: contratos triados antes da assinatura com achados por cláusula, base legal citada e veredito somente após checkpoint humano. É definição registrada a partir da dor e das funcionalidades reais deste repositório, sem telemetria afirmada e sem número de uso inventado.

Resultado buscado, ligado à North Star: A pequena empresa assina sabendo onde está o risco, ou renegocia a cláusula abusiva antes que ela vire prejuízo.

Oportunidades, a partir da dor real:

1. Cláusula abusiva só aparece quando o conflito já começou, porque ninguém lê o contrato inteiro com atenção jurídica.
2. Revisão profissional de todo contrato é cara e lenta para a rotina de uma pequena empresa.
3. Modelo de linguagem sem trava inventa jurisprudência e gera falsa segurança.

Soluções comparadas:

| Solução | Veredito | Motivo |
|---|---|---|
| Fluxo de agentes com segmentação, análise por cláusula, checkpoint humano e relatório com base legal (adotada) | Adotada | Combina velocidade da triagem com decisão humana obrigatória e citação verificável de CDC e Código Civil. |
| Chat livre que responde se o contrato é bom ou ruim | Descartada | Resposta solta não aponta a cláusula, não cita base legal de forma auditável e esconde o raciocínio. |
| Biblioteca de modelos de contrato prontos | Adiada | Ajuda a redigir, mas não resolve revisar o contrato que a outra parte impôs, que é a dor imediata. |
| Parecer automático final sem humano | Descartada | Transformaria triagem em aconselhamento jurídico e removeria a trava que dá legitimidade ao veredito. |

Teste de suposição: Suposição: o checkpoint humano aumenta a confiança sem travar o uso. Teste: acompanhar revisores usando os exemplos abusivo e equilibrado e registrar se aprovam, rejeitam ou pedem ajuste, com o motivo. Limiar declarado como hipótese: pelo menos 8 em 10 concluem o checkpoint sem abandonar e citam um achado concreto. Abaixo disso, a tela do checkpoint é redesenhada.

## Classificação de Kano (A158)

Origem declarada: hipótese registrada a partir do README e das funcionalidades reais do repositório, sem amostra de clientes e sem coeficiente de satisfação ou de insatisfação inventado. Coeficiente só entra quando houver o par de perguntas funcional e disfuncional aplicado a amostra real. Regra: funcionalidade Obrigatória incompleta reprova o lançamento; Indiferente ou Reversa não entram sem justificativa registrada.

| Funcionalidade | Classe de Kano | Justificativa |
|---|---|---|
| Checkpoint humano obrigatório antes do veredito | Obrigatória | Sem decisão humana não há relatório; é a trava ética e jurídica do produto. |
| Base legal citada por achado, sem jurisprudência inventada | Obrigatória | Achado sem artigo verificável é chute e pode induzir a decisão errada. |
| Aviso de que não é aconselhamento jurídico | Obrigatória | Evita que a triagem seja tomada como parecer profissional. |
| Classificação de risco por cláusula em quatro níveis | Unidimensional | Quanto melhor a calibragem do risco, mais útil a priorização da renegociação. |
| Catálogo de cláusulas abusivas comuns detectáveis | Unidimensional | Cobertura maior de padrões reais aumenta a chance de pegar o abuso presente. |
| Fallback determinístico por regras para uso offline e gratuito | Atrativa | Funcionar sem chave paga e sem enviar o contrato surpreende positivamente quem tem sigilo. |
| Relatório em JSON além do texto | Atrativa | Permite integrar a triagem a outro fluxo sem retrabalho. |
| Avatar animado do revisor na interface | Indiferente | Não melhora detecção nem compreensão do risco. |
| Envio automático do contrato a provedor externo sem aviso | Reversa | Quebra sigilo comercial e a promessa de controle local. |
