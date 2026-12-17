/* Contrato Revisor — demonstração web.
   O motor de regras aqui é o espelho do motor Python (src/contrato_revisor/regras.py):
   mesmos padrões, mesmas bases legais, mesma pontuação. Tudo roda no navegador;
   nenhum dado sai desta página. Nenhuma saída de console é produzida. */
(function () {
  "use strict";

  var TAMANHO_MAXIMO = 500000;

  /* ---------- utilidades ---------- */

  function normalizar(texto) {
    return texto
      .toLowerCase()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .replace(/\s+/g, " ")
      .trim();
  }

  function escapar(texto) {
    return texto;
  }

  /* Todo texto de usuário vai ao DOM via textContent (nunca innerHTML),
     então não há XSS mesmo com contrato malicioso. */
  function el(tag, texto, classe) {
    var node = document.createElement(tag);
    if (texto !== undefined && texto !== null) node.textContent = texto;
    if (classe) node.className = classe;
    return node;
  }

  /* ---------- regras (espelho de regras.py) ---------- */

  var REGRAS = [
    {
      id: "multa-desproporcional", titulo: "Multa desproporcional", risco: "alto",
      base: "CDC, art. 51, IV e § 1º, III; CC, art. 412",
      explicacao: "A cláusula prevê multa que pode ser desproporcional ao valor da obrigação. O CDC considera abusiva a cláusula que estabeleça obrigações iníquas ou que coloquem o consumidor em desvantagem exagerada, e o Código Civil limita a cláusula penal ao valor da obrigação principal.",
      recomendacao: "Negociar um teto para a multa (ex.: proporcional ao valor restante do contrato) e pedir que a multa seja recíproca — a mesma multa deve valer para os dois lados.",
      padroes: [/multa\s+(rescisoria|por\s+rescisao|compensatoria)/, /multa\s+de\s+([5-9]|[1-9][0-9]+)\s*%/, /penalidade\s+de\s+\d+\s*%/, /clausula\s+penal/],
      agravantes: [/de\s+(2[0-9]|[3-9][0-9]|100)\s*%/, /multa\s+.*valor\s+total\s+do\s+contrato/],
      riscoAgravado: "critico"
    },
    {
      id: "foro-distante", titulo: "Foro distante ou imposto", risco: "medio",
      base: "CDC, art. 51, VII; CC, art. 423",
      explicacao: "A cláusula elege um foro distante do domicílio da parte mais fraca ou impõe foro sem alternativa. O CDC considera abusiva a cláusula que determine a utilização compulsória de arbitragem ou foro que dificulte o acesso à justiça.",
      recomendacao: "Pedir que o foro seja o do domicílio da parte contratante ou, no mínimo, que haja foro alternativo mais próximo.",
      padroes: [/foro\s+exclusivo/, /foro\s+.*renuncia\s+(expressa\s+)?a\s+qualquer\s+outro/, /renuncia\s+(expressa\s+)?a\s+qualquer\s+outro\s+foro/, /competencia\s+exclusiva\s+.*foro/],
      agravantes: [/foro\s+.*renuncia.*(outro|qualquer|demais)/, /foro\s+exclusivo.*renuncia/],
      riscoAgravado: "alto"
    },
    {
      id: "renovacao-automatica", titulo: "Renovação automática sem aviso prévio", risco: "alto",
      base: "CDC, art. 51, IV e X; CC, art. 422 (boa-fé objetiva)",
      explicacao: "O contrato se renova automaticamente sem que a parte seja avisada com antecedência e sem uma forma simples de cancelar. A renovação silenciosa prende o contratante a um novo período que ele não escolheu.",
      recomendacao: "Exigir aviso prévio por escrito (ex.: 30 dias antes do fim do prazo) e um canal simples de cancelamento, sem multa, dentro desse prazo.",
      padroes: [/renovacao\s+automatica/, /prorrogad[oa]\s+automaticamente/, /renova-se\s+automaticamente/, /prorrogacao\s+automatica/]
    },
    {
      id: "limitacao-responsabilidade-unilateral", titulo: "Limitação unilateral de responsabilidade do fornecedor", risco: "alto",
      base: "CDC, art. 51, I; CC, art. 424",
      explicacao: "A cláusula limita ou exclui a responsabilidade do fornecedor por vícios, falhas ou danos, enquanto mantém a responsabilidade integral da outra parte. O CDC veda cláusulas que impossibilitem ou atenuem a responsabilidade do fornecedor por vícios.",
      recomendacao: "Pedir a remoção da limitação ou, no mínimo, que a limitação seja recíproca e proporcional, com exceções para dolo e culpa grave.",
      padroes: [/(fornecedor|contratada|prestadora)\s+nao\s+se\s+responsabiliza/, /isenta?\s+de\s+(qualquer\s+)?responsabilidade/, /limitacao\s+de\s+responsabilidade/, /em\s+nenhuma\s+hipotese\s+.*responsabilizad/, /nao\s+garante\s+.*(resultado|disponibilidade|funcionamento)/],
      agravantes: [/isenta?\s+de\s+qualquer\s+responsabilidade/, /renuncia\s+.*(indenizacao|reparacao)/],
      riscoAgravado: "critico"
    },
    {
      id: "rescisao-unilateral", titulo: "Rescisão unilateral sem aviso ou indenização", risco: "alto",
      base: "CDC, art. 51, XI e XIII; CC, art. 473",
      explicacao: "Só um dos lados pode rescindir o contrato, ou pode fazê-lo sem aviso prévio e sem indenizar a outra parte. O CDC veda a cláusula que autorize o fornecedor a rescindir unilateralmente sem as mesmas condições dadas ao consumidor.",
      recomendacao: "Exigir simetria: o mesmo direito de rescisão, com o mesmo aviso prévio, para os dois lados, e indenização quando a rescisão for imotivada.",
      padroes: [/rescindir\s+unilateralmente/, /rescisao\s+unilateral/, /rescindir\s+.*a\s+qualquer\s+tempo.*sem\s+(aviso|indenizacao|onus)/, /cancelar\s+.*a\s+qualquer\s+momento.*sem\s+(aviso|indenizacao)/]
    },
    {
      id: "reajuste-unilateral", titulo: "Reajuste unilateral de preço", risco: "medio",
      base: "CDC, art. 51, X e XIII; CC, art. 422",
      explicacao: "O fornecedor pode alterar o preço a seu critério, sem índice objetivo e sem aviso. O CDC veda a variação do preço de maneira unilateral pelo fornecedor.",
      recomendacao: "Exigir índice objetivo e público (ex.: IPCA), periodicidade definida e aviso prévio mínimo de 30 dias.",
      padroes: [/reajuste\s+.*(a\s+criterio|unilateralmente|a\s+seu\s+exclusivo\s+criterio)/, /alterar\s+o\s+(preco|valor)\s+.*(a\s+qualquer\s+tempo|unilateralmente)/, /preco\s+poder[aá]\s+ser\s+alterado\s+.*sem\s+aviso/],
      agravantes: [/reajuste\s+.*sem\s+aviso/, /a\s+seu\s+exclusivo\s+criterio/],
      riscoAgravado: "alto"
    },
    {
      id: "renuncia-direitos", titulo: "Renúncia a direitos do consumidor", risco: "critico",
      base: "CDC, art. 51, I e II; CC, art. 424",
      explicacao: "A cláusula faz a parte renunciar a direitos garantidos por lei (reembolso, reparação, arrependimento). Direitos do consumidor são irrenunciáveis: a renúncia em contrato de adesão é nula.",
      recomendacao: "Pedir a remoção integral da renúncia. Se o fornecedor insistir, não assinar sem orientação jurídica.",
      padroes: [/renuncia\s+.*(direito|reembolso|indenizacao|arrependimento)/, /abre\s+mao\s+de\s+(qualquer\s+)?direito/, /nao\s+ter[aá]\s+direito\s+a\s+(reembolso|indenizacao|restituicao)/]
    },
    {
      id: "arbitragem-imposta", titulo: "Arbitragem compulsória imposta", risco: "alto",
      base: "CDC, art. 51, VII; Lei 9.307/1996, art. 4º, § 2º",
      explicacao: "A cláusula impõe arbitragem e afasta o Poder Judiciário, sem que a parte mais fraca tenha escolhido isso livremente. Em contratos de adesão, a cláusula compromissória só vale se a parte aderente tomar a iniciativa ou concordar expressamente.",
      recomendacao: "Pedir que a arbitragem seja opcional e que o acesso ao Judiciário seja preservado, ou que a escolha seja feita em documento separado e destacado.",
      padroes: [/arbitragem\s+(compulsoria|obrigatoria)/, /renuncia\s+.*(ao\s+)?poder\s+judiciario/, /disputas\s+.*resolvidas\s+exclusivamente\s+por\s+arbitragem/, /clausula\s+compromissoria/]
    },
    {
      id: "onus-prova-invertido", titulo: "Inversão do ônus da prova contra o consumidor", risco: "alto",
      base: "CDC, art. 51, VI; CDC, art. 6º, VIII",
      explicacao: "A cláusula inverte o ônus da prova em prejuízo do consumidor — cabe a ele provar que o fornecedor errou. O CDC veda a inversão do ônus da prova em prejuízo do consumidor.",
      recomendacao: "Pedir a remoção da inversão: quem deve provar a regularidade do serviço é quem o prestou.",
      padroes: [/[oô]nus\s+da\s+prova\s+.*(consumidor|contratante|cliente)/, /caber[aá]\s+ao\s+(consumidor|contratante|cliente)\s+provar/, /presume-se\s+.*(correto|regular|devido)/]
    },
    {
      id: "juros-mora-abusivos", titulo: "Juros de mora ou multa moratória acima do usual", risco: "alto",
      base: "CDC, art. 51, IV e § 1º; CC, art. 406; Lei 8.078/1990, art. 52, § 1º",
      explicacao: "A cláusula prevê juros de mora ou multa moratória em patamar acima do usual (a multa moratória em relações de consumo é limitada a 2% sobre o valor da prestação, e os juros de mora usuais são de 1% ao mês).",
      recomendacao: "Negociar juros de mora de 1% ao mês e multa moratória limitada a 2%, conforme o padrão das relações de consumo.",
      padroes: [/juros\s+de\s+mora\s+de\s+([2-9]|[1-9][0-9])\s*%\s*(ao\s+mes|a\.m\.)/, /multa\s+moratoria\s+de\s+([3-9]|[1-9][0-9])\s*%/, /juros\s+.*(5|10)\s*%\s*ao\s+mes/]
    },
    {
      id: "alteracao-unilateral", titulo: "Alteração unilateral das condições do contrato", risco: "alto",
      base: "CDC, art. 51, XIII; CC, art. 422",
      explicacao: "O fornecedor pode mudar as condições do contrato quando quiser, sem concordância da outra parte. O CDC veda a cláusula que autorize o fornecedor a modificar unilateralmente o conteúdo ou a qualidade do contrato após sua celebração.",
      recomendacao: "Exigir que qualquer alteração dependa de concordância expressa por escrito das duas partes.",
      padroes: [/modificar\s+unilateralmente/, /alterar\s+.*(unilateralmente|a\s+seu\s+criterio)/, /reserva-se\s+o\s+direito\s+de\s+(alterar|modificar|mudar)/]
    },
    {
      id: "confidencialidade-excessiva", titulo: "Confidencialidade excessiva com multa alta", risco: "medio",
      base: "CDC, art. 51, IV; CC, art. 422",
      explicacao: "A cláusula impõe sigilo amplo (até sobre a existência do contrato) com multa pesada por qualquer divulgação, inclusive para buscar orientação jurídica ou denunciar ilegalidade.",
      recomendacao: "Pedir exceção expressa para orientação jurídica, denúncia a autoridades e cumprimento de obrigação legal, e um teto razoável para a multa.",
      padroes: [/confidencialidade\s+.*multa/, /sigilo\s+.*multa\s+de/, /nao\s+(poder[aá]\s+)?divulgar.*sob\s+pena\s+de\s+multa/]
    },
    {
      id: "fidelidade-multa", titulo: "Fidelidade com multa por cancelamento antecipado", risco: "medio",
      base: "CDC, art. 51, IV; CC, art. 412",
      explicacao: "O contrato prende o contratante por um prazo mínimo e cobra multa alta por cancelamento antecipado, sem proporcionalidade com o tempo restante.",
      recomendacao: "Negociar multa proporcional ao tempo restante (decrescente mês a mês) e a possibilidade de cancelamento sem multa após certo prazo.",
      padroes: [/fidelidade\s+de\s+\d+\s*meses/, /permanencia\s+minima\s+de\s+\d+\s*meses/, /cancelamento\s+antecipado\s+.*multa/]
    },
    {
      id: "tacita-aceitacao", titulo: "Aceitação tácita de alterações", risco: "medio",
      base: "CDC, art. 51, IV; CC, art. 111",
      explicacao: "O silêncio da parte é tratado como concordância com alterações de preço ou condições. O silêncio só vale como aceitação quando as circunstâncias ou os usos o autorizarem — e nunca para impor condição nova em contrato de adesão.",
      recomendacao: "Exigir que toda alteração dependa de aceite expresso, nunca do silêncio.",
      padroes: [/silencio\s+.*(aceitacao|concordancia|anuencia)/, /ausencia\s+de\s+manifestacao\s+.*(aceite|concordancia)/, /considerar-se-a\s+aceito/]
    }
  ];

  var PESO = { baixo: 0, medio: 1, alto: 3, critico: 5 };
  var ROTULO = { baixo: "Baixo", medio: "Médio", alto: "Alto", critico: "Crítico" };

  /* ---------- segmentação (espelho de segmentacao.py) ---------- */

  var NUMERAIS = {
    primeira: 1, segunda: 2, terceira: 3, quarta: 4, quinta: 5,
    sexta: 6, setima: 7, oitava: 8, nona: 9, decima: 10
  };

  function paraNumero(rotulo) {
    var r = rotulo.trim().toLowerCase();
    if (/^\d+$/.test(r)) return parseInt(r, 10);
    if (NUMERAIS[r]) return NUMERAIS[r];
    var mapa = { i: 1, v: 5, x: 10, l: 50, c: 100, d: 500, m: 1000 };
    var total = 0, anterior = 0;
    for (var i = r.length - 1; i >= 0; i--) {
      var valor = mapa[r[i]] || 0;
      if (valor < anterior) total -= valor;
      else { total += valor; anterior = valor; }
    }
    return total > 0 ? total : 0;
  }

  function segmentar(texto) {
    var re = /^\s*(?:cl[aá]usula|art\.?|artigo)\s+([0-9]+|[ivxlcdm]+|primeira|segunda|terceira|quarta|quinta|sexta|s[eé]tima|oitava|nona|d[eé]cima)(?:ª|º|\.|\))?[ \t]*(?:[-–—:.]?[ \t]*([^\n]{1,40}))?/gim;
    var matches = [];
    var m;
    while ((m = re.exec(texto)) !== null) matches.push(m);
    if (matches.length < 2) {
      var reNum = /^\s*(\d{1,3})[.)]\s+([^\n]{1,80})/gm;
      var nums = [];
      while ((m = reNum.exec(texto)) !== null) nums.push(m);
      if (nums.length >= 2) matches = nums;
    }
    if (matches.length < 2) {
      if (texto.trim().length > 20000) {
        throw new Error("Uma cláusula excede 20000 caracteres; verifique as quebras de cláusula.");
      }
      return [{ numero: 1, titulo: "", texto: texto.trim() }];
    }
    var clausulas = [];
    // Preâmbulo como cláusula 0 (espelho de segmentacao.py): risco fora
    // de cláusula numerada não some da análise. Título e nota entre
    // parênteses não são cláusula.
    var bruto = texto.slice(0, matches[0].index).trim();
    if (bruto) {
      var linhasPre = bruto.split("\n").map(function (l) { return l.trim(); }).filter(Boolean);
      if (linhasPre.length) {
        var primeira = linhasPre[0];
        var letras = primeira.replace(/[^A-Za-zÀ-ÿ]/g, "");
        var maiusculas = letras.replace(/[^A-ZÀ-Þ]/g, "").length;
        if (primeira.length <= 120 && letras && (maiusculas / letras.length >= 0.7 ||
            /^(contrato|termo)/i.test(primeira))) linhasPre = linhasPre.slice(1);
      }
      linhasPre = linhasPre.filter(function (l) { return !(l[0] === "(" && l[l.length - 1] === ")"); });
      if (linhasPre.length) {
        clausulas.push({ numero: 0, titulo: "Preâmbulo", texto: linhasPre.join("\n") });
      }
    }
    for (var i = 0; i < matches.length; i++) {
      var match = matches[i];
      var inicio = match.index + match[0].length;
      var fim = i + 1 < matches.length ? matches[i + 1].index : texto.length;
      var corpo = texto.slice(inicio, fim).trim();
      if (!corpo && i + 1 < matches.length) continue;
      var titulo = (match[2] || "").trim().replace(/^[-–—:. ]+/, "").replace(/\.$/, "");
      clausulas.push({ numero: paraNumero(match[1]) || clausulas.length + 1, titulo: titulo, texto: corpo });
    }
    var semPreambulo = clausulas.filter(function (c) { return c.numero !== 0; });
    var numeros = semPreambulo.map(function (c) { return c.numero; });
    var ordenados = numeros.slice().sort(function (a, b) { return a - b; });
    var emOrdem = numeros.every(function (n, idx) { return n === ordenados[idx]; });
    var unicos = new Set(numeros).size === numeros.length;
    if (!emOrdem || !unicos) {
      var proximo = 1;
      clausulas = clausulas.map(function (c) {
        return c.numero === 0 ? c : { numero: proximo++, titulo: c.titulo, texto: c.texto };
      });
    }
    // Tetos espelhados de validacao.py: rejeitar, nunca truncar em silêncio.
    if (clausulas.length > 500) throw new Error("O contrato tem mais de 500 cláusulas; divida o texto.");
    for (var j = 0; j < clausulas.length; j++) {
      if (clausulas[j].texto.length > 20000) {
        throw new Error("Uma cláusula excede 20000 caracteres; verifique as quebras de cláusula.");
      }
    }
    return clausulas;
  }

  /* ---------- análise ---------- */

  function analisarClausula(clausula) {
    var texto = normalizar(clausula.texto);
    var achados = [];
    REGRAS.forEach(function (regra) {
      var trecho = "";
      for (var i = 0; i < regra.padroes.length; i++) {
        var achado = regra.padroes[i].exec(texto);
        if (achado) { trecho = achado[0]; break; }
      }
      if (!trecho) return;
      var risco = regra.risco;
      if (regra.riscoAgravado) {
        for (var j = 0; j < (regra.agravantes || []).length; j++) {
          if (regra.agravantes[j].test(texto)) { risco = regra.riscoAgravado; break; }
        }
      }
      achados.push({
        regraId: regra.id, titulo: regra.titulo, risco: risco,
        base: regra.base, explicacao: regra.explicacao,
        recomendacao: regra.recomendacao, trecho: trecho
      });
    });
    return achados;
  }

  function riscoDaClausula(achados) {
    var maior = "baixo";
    achados.forEach(function (a) {
      if (PESO[a.risco] > PESO[maior]) maior = a.risco;
    });
    return maior;
  }

  function calcularVeredito(pontuacao, temCritico) {
    if (temCritico || pontuacao >= 6) return "Risco alto — não assinar sem orientação jurídica.";
    if (pontuacao >= 3) return "Riscos relevantes — negociar as cláusulas sinalizadas antes de assinar.";
    if (pontuacao >= 1) return "Riscos baixos — revisar os pontos sinalizados antes de assinar.";
    return "Sem riscos relevantes detectados nas cláusulas analisadas.";
  }

  /* ---------- exemplos (espelhos de examples/*.txt) ---------- */

  var EXEMPLOS = {
    abusivo: "CONTRATO DE PRESTAÇÃO DE SERVIÇOS — EXEMPLO COM CLÁUSULAS ABUSIVAS\n(Este é um contrato fictício, criado apenas para demonstração.)\n\nCLÁUSULA PRIMEIRA — DO OBJETO\nA CONTRATADA prestará serviços de gestão de redes sociais à CONTRATANTE, conforme plano contratado.\n\nCLÁUSULA SEGUNDA — DO PREÇO E DO REAJUSTE\nO preço mensal é de R$ 1.500,00 (mil e quinhentos reais). A CONTRATADA poderá alterar o preço a seu exclusivo critério, a qualquer tempo, sem aviso prévio, e o silêncio da CONTRATANTE será considerado aceitação do novo valor.\n\nCLÁUSULA TERCEIRA — DA MULTA RESCISÓRIA\nEm caso de rescisão antecipada pela CONTRATANTE, será devida multa rescisória de 50% do valor total do contrato, sem limite, além de multa moratória de 5% e juros de mora de 5% ao mês em caso de atraso.\n\nCLÁUSULA QUARTA — DA RENOVAÇÃO\nO presente contrato renova-se automaticamente por iguais períodos, sem aviso prévio, e a CONTRATANTE somente poderá cancelar mediante pagamento da multa prevista na Cláusula Terceira.\n\nCLÁUSULA QUINTA — DA RESPONSABILIDADE\nA CONTRATADA não se responsabiliza por qualquer dano, perda ou prejuízo decorrente dos serviços prestados, isenta de qualquer responsabilidade, ainda que por falha de seus prepostos. A CONTRATANTE renuncia a qualquer direito a indenização ou reembolso.\n\nCLÁUSULA SEXTA — DO FORO E DA ARBITRAGEM\nFica eleito o foro exclusivo da comarca de São Paulo/SP, com renúncia expressa a qualquer outro, por mais privilegiado que seja. Eventuais disputas serão resolvidas exclusivamente por arbitragem compulsória, com renúncia ao Poder Judiciário. Caberá ao consumidor provar qualquer irregularidade nos serviços.\n\nCLÁUSULA SÉTIMA — DA RESCISÃO\nA CONTRATADA poderá rescindir unilateralmente este contrato a qualquer tempo, sem aviso e sem indenização. A CONTRATANTE, por sua vez, somente poderá rescindir mediante aviso prévio de 90 dias e pagamento da multa da Cláusula Terceira.\n\nCLÁUSULA OITAVA — DA CONFIDENCIALIDADE\nA CONTRATANTE não poderá divulgar a existência ou o conteúdo deste contrato, sob pena de multa de R$ 50.000,00 (cinquenta mil reais), inclusive para buscar orientação jurídica.",
    equilibrado: "CONTRATO DE PRESTAÇÃO DE SERVIÇOS — EXEMPLO EQUILIBRADO\n(Este é um contrato fictício, criado apenas para demonstração.)\n\nCLÁUSULA PRIMEIRA — DO OBJETO\nA CONTRATADA prestará serviços de gestão de redes sociais à CONTRATANTE, conforme plano contratado e descrito no Anexo I.\n\nCLÁUSULA SEGUNDA — DO PREÇO E DO REAJUSTE\nO preço mensal é de R$ 1.500,00 (mil e quinhentos reais). O reajuste anual seguirá o IPCA acumulado, com aviso prévio de 30 dias, e qualquer alteração de preço dependerá de concordância expressa por escrito das duas partes.\n\nCLÁUSULA TERCEIRA — DA MULTA RESCISÓRIA\nEm caso de rescisão antecipada por qualquer das partes, será devida multa proporcional ao tempo restante do contrato, limitada a 10% do valor restante. A multa é recíproca e vale para os dois lados.\n\nCLÁUSULA QUARTA — DA RENOVAÇÃO\nO contrato terá prazo de 12 meses. A renovação dependerá de aviso por escrito com 30 dias de antecedência e de concordância expressa da CONTRATANTE, que poderá cancelar sem multa dentro desse prazo.\n\nCLÁUSULA QUINTA — DA RESPONSABILIDADE\nCada parte responde pelos danos que causar à outra, na medida de sua culpa, nos termos da lei. Nenhuma das partes limita sua responsabilidade por dolo ou culpa grave.\n\nCLÁUSULA SEXTA — DO FORO\nFica eleito o foro da comarca do domicílio da CONTRATANTE, sem prejuízo do acesso ao Poder Judiciário por qualquer das partes.\n\nCLÁUSULA SÉTIMA — DA RESCISÃO\nQualquer das partes poderá rescindir o contrato mediante aviso prévio de 30 dias, por escrito, sem prejuízo da multa proporcional prevista na Cláusula Terceira.\n\nCLÁUSULA OITAVA — DO ATRASO\nEm caso de atraso no pagamento, incidem juros de mora de 1% ao mês e multa moratória de 2%, conforme o padrão das relações de consumo.",
    simples: "CONTRATO DE PRESTAÇÃO DE SERVIÇOS DE LIMPEZA — EXEMPLO SIMPLES\n(Este é um contrato fictício, criado apenas para demonstração.)\n\nCLÁUSULA PRIMEIRA — DO OBJETO\nA CONTRATADA prestará serviços de limpeza semanal no escritório da CONTRATANTE, às segundas e quintas-feiras, no horário comercial.\n\nCLÁUSULA SEGUNDA — DO PREÇO\nO preço mensal é de R$ 900,00 (novecentos reais), pago até o dia 10 de cada mês por transferência bancária.\n\nCLÁUSULA TERCEIRA — DO PRAZO\nO contrato terá prazo de 6 meses, contados da assinatura, e poderá ser renovado por acordo escrito entre as partes.\n\nCLÁUSULA QUARTA — DAS OBRIGAÇÕES\nA CONTRATADA fornecerá os produtos e equipamentos de limpeza. A CONTRATANTE garantirá o acesso ao local nos horários combinados."
  };

  /* ---------- interface ---------- */

  var areaTexto = document.getElementById("texto-contrato");
  var erroEl = document.getElementById("mensagem-erro");
  var secaoCheckpoint = document.getElementById("secao-checkpoint");
  var secaoRelatorio = document.getElementById("secao-relatorio");
  var resultado = null;

  function mostrarErro(mensagem) {
    erroEl.textContent = mensagem;
    erroEl.hidden = false;
  }

  function limparErro() {
    erroEl.textContent = "";
    erroEl.hidden = true;
  }

  function marcarEtapa(etapa, estado) {
    var nos = document.querySelectorAll("#grafo .no");
    nos.forEach(function (no) {
      if (no.getAttribute("data-etapa") === etapa) {
        no.classList.remove("ativo", "feito");
        if (estado) no.classList.add(estado);
      }
    });
  }

  function resetarGrafo() {
    document.querySelectorAll("#grafo .no").forEach(function (no) {
      no.classList.remove("ativo", "feito");
    });
  }

  function esperar(ms) {
    return new Promise(function (resolve) { setTimeout(resolve, ms); });
  }

  function validarTexto(texto) {
    if (!texto || !texto.trim()) return "Cole o texto do contrato ou carregue um exemplo.";
    if (texto.length > TAMANHO_MAXIMO) return "O contrato excede o tamanho máximo de 500 KB.";
    return "";
  }

  function revisar() {
    limparErro();
    secaoCheckpoint.hidden = true;
    secaoRelatorio.hidden = true;
    resetarGrafo();
    var texto = areaTexto.value;
    var problema = validarTexto(texto);
    if (problema) { mostrarErro(problema); return; }
    var limpo = texto.split("").filter(function (c) {
      return c === "\n" || c === "\t" || c.charCodeAt(0) >= 32;
    }).join("");
    marcarEtapa("ingestao", "ativo");
    esperar(250).then(function () {
      marcarEtapa("ingestao", "feito");
      marcarEtapa("segmentacao", "ativo");
      return esperar(250);
    }).then(function () {
      var clausulas = segmentar(limpo);
      marcarEtapa("segmentacao", "feito");
      marcarEtapa("analise", "ativo");
      return esperar(250).then(function () { return clausulas; });
    }).then(function (clausulas) {
      var analises = clausulas.map(function (c) {
        var achados = analisarClausula(c);
        return { clausula: c, achados: achados, risco: riscoDaClausula(achados) };
      });
      var pontuacao = 0;
      var temCritico = false;
      var totalAchados = 0;
      analises.forEach(function (a) {
        a.achados.forEach(function (achado) {
          pontuacao += PESO[achado.risco];
          if (achado.risco === "critico") temCritico = true;
          totalAchados += 1;
        });
      });
      resultado = {
        texto: limpo, analises: analises, pontuacao: pontuacao,
        temCritico: temCritico, totalAchados: totalAchados,
        veredito: calcularVeredito(pontuacao, temCritico)
      };
      marcarEtapa("analise", "feito");
      marcarEtapa("checkpoint", "ativo");
      var resumo = document.getElementById("resumo-checkpoint");
      resumo.textContent = clausulas.length + " cláusulas analisadas, " + totalAchados +
        " achados, pontuação de risco " + pontuacao + ".";
      secaoCheckpoint.hidden = false;
      secaoCheckpoint.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }).catch(function (erro) {
      // Teto de cláusulas/tamanho: erro em tela, console silencioso (A39).
      mostrarErro(erro && erro.message ? erro.message : "Não foi possível segmentar o contrato.");
      resetarGrafo();
    });
  }

  function emitirRelatorio() {
    if (!resultado) return;
    marcarEtapa("checkpoint", "feito");
    marcarEtapa("relatorio", "feito");
    secaoCheckpoint.hidden = true;
    var vereditoEl = document.getElementById("veredito");
    vereditoEl.textContent = resultado.veredito;
    vereditoEl.className = "veredito " + (resultado.pontuacao === 0 ? "baixo" : resultado.pontuacao < 6 ? "medio" : "");
    var resumoEl = document.getElementById("resumo-risco");
    resumoEl.textContent = "";
    var contagem = { baixo: 0, medio: 0, alto: 0, critico: 0 };
    resultado.analises.forEach(function (a) { contagem[a.risco] += 1; });
    var itens = [
      ["Cláusulas analisadas", String(resultado.analises.length)],
      ["Achados", String(resultado.totalAchados)],
      ["Pontuação de risco", String(resultado.pontuacao)],
      ["Baixo", String(contagem.baixo)],
      ["Médio", String(contagem.medio)],
      ["Alto", String(contagem.alto)],
      ["Crítico", String(contagem.critico)],
      ["Aprovado no checkpoint humano por", "você, nesta sessão"]
    ];
    itens.forEach(function (par) {
      resumoEl.appendChild(el("dt", par[0]));
      resumoEl.appendChild(el("dd", par[1]));
    });
    var listaEl = document.getElementById("clausulas");
    listaEl.textContent = "";
    resultado.analises.forEach(function (analise) {
      var bloco = el("article", null, "clausula");
      var titulo = el("h3", (analise.clausula.numero === 0 ? "Preâmbulo" : "Cláusula " + analise.clausula.numero) +
        (analise.clausula.titulo ? " — " + analise.clausula.titulo : ""));
      var selo = el("span", "risco " + ROTULO[analise.risco], "selo-risco " + analise.risco);
      titulo.appendChild(selo);
      bloco.appendChild(titulo);
      if (analise.achados.length === 0) {
        bloco.appendChild(el("p", "Nenhum risco detectado nesta cláusula."));
      } else {
        analise.achados.forEach(function (achado) {
          var item = el("div", null, "achado");
          item.appendChild(el("strong", "[" + ROTULO[achado.risco] + "] " + achado.titulo));
          item.appendChild(el("p", "Base legal: " + achado.base));
          item.appendChild(el("p", "Por quê: " + achado.explicacao));
          item.appendChild(el("p", "O que fazer: " + achado.recomendacao));
          if (achado.trecho) item.appendChild(el("p", "Trecho: “" + achado.trecho + "”", "trecho"));
          bloco.appendChild(item);
        });
      }
      listaEl.appendChild(bloco);
    });
    secaoRelatorio.hidden = false;
    secaoRelatorio.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  function escaparMarkdown(texto) {
    return String(texto).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/([\\`*_[\]()#|!~])/g, "\\$1").replace(/\s*\n\s*/g, " ");
  }

  function gerarMarkdown() {
    if (!resultado) return "";
    var linhas = ["# Revisão de contrato", "", "**Veredito:** " + resultado.veredito, "",
      "- Cláusulas analisadas: " + resultado.analises.length,
      "- Achados: " + resultado.totalAchados,
      "- Pontuação de risco: " + resultado.pontuacao, "",
      "## Cláusulas analisadas", ""];
    resultado.analises.forEach(function (analise) {
      linhas.push("### " + (analise.clausula.numero === 0 ? "Preâmbulo" : "Cláusula " + analise.clausula.numero) +
        (analise.clausula.titulo && analise.clausula.numero !== 0
          ? " — " + escaparMarkdown(analise.clausula.titulo) : "") +
        " — risco " + ROTULO[analise.risco]);
      linhas.push("");
      if (analise.achados.length === 0) {
        linhas.push("Nenhum risco detectado nesta cláusula.");
      } else {
        analise.achados.forEach(function (achado) {
          linhas.push("- **[" + ROTULO[achado.risco] + "] " + achado.titulo + "**");
          linhas.push("  - Base legal: " + achado.base);
          linhas.push("  - Por quê: " + achado.explicacao);
          linhas.push("  - O que fazer: " + achado.recomendacao);
        });
      }
      linhas.push("");
    });
    linhas.push("---", "",
      "Este relatório é uma ferramenta de triagem: ele sinaliza cláusulas que merecem atenção e cita a base legal correspondente. Não é aconselhamento jurídico e não substitui a revisão de um advogado.");
    return linhas.join("\n");
  }

  /* ---------- eventos ---------- */

  document.getElementById("botao-revisar").addEventListener("click", revisar);

  document.getElementById("botao-aprovar").addEventListener("click", emitirRelatorio);

  document.getElementById("botao-rejeitar").addEventListener("click", function () {
    resultado = null;
    resetarGrafo();
    secaoCheckpoint.hidden = true;
    mostrarErro("Revisão rejeitada no checkpoint humano. Nenhum relatório foi emitido.");
  });

  document.getElementById("botao-nova").addEventListener("click", function () {
    resultado = null;
    resetarGrafo();
    secaoRelatorio.hidden = true;
    secaoCheckpoint.hidden = true;
    areaTexto.value = "";
    areaTexto.focus();
  });

  document.getElementById("botao-baixar").addEventListener("click", function () {
    if (!resultado) return;
    var blob = new Blob([gerarMarkdown()], { type: "text/markdown;charset=utf-8" });
    var url = URL.createObjectURL(blob);
    var link = document.createElement("a");
    link.href = url;
    link.download = "relatorio-contrato-revisor.md";
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
  });

  document.getElementById("arquivo-contrato").addEventListener("change", function (evento) {
    limparErro();
    var arquivo = evento.target.files && evento.target.files[0];
    if (!arquivo) return;
    var nome = arquivo.name.toLowerCase();
    if (nome.indexOf(".txt") !== nome.length - 4 && nome.indexOf(".md") !== nome.length - 3) {
      mostrarErro("O arquivo precisa ser .txt ou .md.");
      return;
    }
    if (arquivo.size > TAMANHO_MAXIMO) {
      mostrarErro("O arquivo excede 500 KB.");
      return;
    }
    var leitor = new FileReader();
    leitor.onload = function () { areaTexto.value = String(leitor.result || ""); };
    leitor.onerror = function () { mostrarErro("Não foi possível ler o arquivo."); };
    leitor.readAsText(arquivo);
  });

  document.querySelectorAll("[data-exemplo]").forEach(function (botao) {
    botao.addEventListener("click", function () {
      limparErro();
      areaTexto.value = EXEMPLOS[botao.getAttribute("data-exemplo")] || "";
      areaTexto.focus();
    });
  });

  /* Lista de regras na página (conteúdo estático, sem dados do usuário). */
  var listaRegras = document.getElementById("lista-regras");
  REGRAS.forEach(function (regra) {
    var item = el("li");
    item.appendChild(el("strong", regra.titulo + " "));
    item.appendChild(el("small", "— " + regra.base + " · risco " + ROTULO[regra.risco]));
    listaRegras.appendChild(item);
  });
  var carregando = document.getElementById("estado-carregando");
  if (carregando) carregando.remove();
})();
