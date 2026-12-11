"""Catálogo de regras de detecção de cláusulas abusivas.

Cada regra é um padrão determinístico (expressões regulares sobre o texto
da cláusula) com a base legal citada. As bases legais citadas são apenas
estatutos — CDC (Lei 8.078/1990) e Código Civil (Lei 10.406/2002) — sem
nenhuma jurisprudência inventada: este projeto não cita decisões de
tribunais, só os artigos da lei.

Como uma regra funciona:

- ``padroes``: lista de regex (case-insensitive, texto normalizado).
  Basta UM padrão casar para a regra disparar.
- ``risco``: nível de risco quando a regra dispara.
- ``risco_agravado``: nível aplicado quando um padrão agravante também
  casa (ex.: multa com percentual muito alto).
- ``base_legal``: artigo(s) da lei que fundamentam o achado.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .modelos import Achado, Clausula, NivelRisco

# Texto normalizado: minúsculas, sem acento, espaços colapsados. A
# normalização é aplicada tanto aos padrões quanto ao texto analisado,
# para que "cláusula" case com "clausula" e "não" com "nao".
_TRADUCAO = str.maketrans(
    "áàâãéèêíïóôõöúçñ",
    "aaaaeeeiiooooucn",
)


def normalizar(texto: str) -> str:
    """Normaliza texto para comparação insensível a acento e caixa."""
    sem_acento = texto.lower().translate(_TRADUCAO)
    return re.sub(r"\s+", " ", sem_acento).strip()


@dataclass(frozen=True)
class Regra:
    """Uma regra de detecção de cláusula abusiva."""

    regra_id: str
    titulo: str
    risco: NivelRisco
    base_legal: str
    explicacao: str
    recomendacao: str
    padroes: tuple[str, ...]
    agravantes: tuple[str, ...] = ()
    risco_agravado: NivelRisco | None = None

    def analisar(self, clausula: Clausula) -> Achado | None:
        texto = normalizar(clausula.texto)
        trecho = ""
        for padrao in self.padroes:
            achado = re.search(padrao, texto)
            if achado:
                trecho = achado.group(0)
                break
        if not trecho:
            return None
        risco = self.risco
        if self.risco_agravado is not None:
            for agravante in self.agravantes:
                if re.search(agravante, texto):
                    risco = self.risco_agravado
                    break
        return Achado(
            regra_id=self.regra_id,
            titulo=self.titulo,
            risco=risco,
            base_legal=self.base_legal,
            explicacao=self.explicacao,
            recomendacao=self.recomendacao,
            trecho=trecho,
            origem="regras",
        )


REGRAS: tuple[Regra, ...] = (
    Regra(
        regra_id="multa-desproporcional",
        titulo="Multa desproporcional",
        risco=NivelRisco.ALTO,
        risco_agravado=NivelRisco.CRITICO,
        base_legal="CDC, art. 51, IV e § 1º, III; CC, art. 412",
        explicacao=(
            "A cláusula prevê multa que pode ser desproporcional ao valor "
            "da obrigação. O CDC considera abusiva a cláusula que estabeleça "
            "obrigações consideradas iníquas ou que coloquem o consumidor em "
            "desvantagem exagerada, e o Código Civil limita a cláusula penal "
            "ao valor da obrigação principal."
        ),
        recomendacao=(
            "Negociar um teto para a multa (ex.: proporcional ao valor "
            "restante do contrato) e pedir que a multa seja recíproca — a "
            "mesma multa deve valer para os dois lados."
        ),
        padroes=(
            r"multa\s+(rescisoria|por\s+rescisao|compensatoria)",
            # Multa percentual a partir de 5%: abaixo disso (ex.: a multa
            # moratória de 2% do CDC, art. 52, § 1º) não é desproporcional.
            r"multa\s+de\s+([5-9]|[1-9][0-9]+)\s*%",
            r"penalidade\s+de\s+\d+\s*%",
            r"clausula\s+penal",
        ),
        agravantes=(
            r"de\s+(2[0-9]|[3-9][0-9]|100)\s*%",
            r"multa\s+.*valor\s+total\s+do\s+contrato",
        ),
    ),
    Regra(
        regra_id="foro-distante",
        titulo="Foro distante ou imposto",
        risco=NivelRisco.MEDIO,
        risco_agravado=NivelRisco.ALTO,
        base_legal="CDC, art. 51, VII; CC, art. 423",
        explicacao=(
            "A cláusula elege um foro distante do domicílio da parte mais "
            "fraca ou impõe foro sem alternativa. O CDC considera abusiva a "
            "cláusula que determine a utilização compulsória de arbitragem "
            "ou foro que dificulte o acesso à justiça, e cláusulas de adesão "
            "são interpretadas em favor do aderente."
        ),
        recomendacao=(
            "Pedir que o foro seja o do domicílio da parte contratante ou, "
            "no mínimo, que haja foro alternativo mais próximo."
        ),
        padroes=(
            # Só o foro em si não é abusivo: o problema é a exclusividade
            # e a renúncia a qualquer outro foro. Um foro no domicílio da
            # parte contratante ("foro da comarca do domicílio") é legítimo
            # e não dispara esta regra.
            r"foro\s+exclusivo",
            r"foro\s+.*renuncia\s+(expressa\s+)?a\s+qualquer\s+outro",
            r"renuncia\s+(expressa\s+)?a\s+qualquer\s+outro\s+foro",
            r"competencia\s+exclusiva\s+.*foro",
        ),
        agravantes=(
            r"foro\s+.*renuncia.*(outro|qualquer|demais)",
            r"foro\s+exclusivo.*renuncia",
        ),
    ),
    Regra(
        regra_id="renovacao-automatica",
        titulo="Renovação automática sem aviso prévio",
        risco=NivelRisco.ALTO,
        base_legal="CDC, art. 51, IV e X; CC, art. 422 (boa-fé objetiva)",
        explicacao=(
            "O contrato se renova automaticamente sem que a parte seja "
            "avisada com antecedência e sem uma forma simples de cancelar. "
            "A renovação silenciosa prende o contratante a um novo período "
            "que ele não escolheu."
        ),
        recomendacao=(
            "Exigir aviso prévio por escrito (ex.: 30 dias antes do fim do "
            "prazo) e um canal simples de cancelamento, sem multa, dentro "
            "desse prazo."
        ),
        padroes=(
            r"renovac[aã]o\s+automatica",
            r"prorrogad[oa]\s+automaticamente",
            r"renova-se\s+automaticamente",
            r"prorrogacao\s+automatica",
        ),
    ),
    Regra(
        regra_id="limitacao-responsabilidade-unilateral",
        titulo="Limitação unilateral de responsabilidade do fornecedor",
        risco=NivelRisco.ALTO,
        risco_agravado=NivelRisco.CRITICO,
        base_legal="CDC, art. 51, I; CC, art. 424",
        explicacao=(
            "A cláusula limita ou exclui a responsabilidade do fornecedor "
            "por vícios, falhas ou danos, enquanto mantém a responsabilidade "
            "integral da outra parte. O CDC veda cláusulas que impossibilitem "
            "ou atenuem a responsabilidade do fornecedor por vícios."
        ),
        recomendacao=(
            "Pedir a remoção da limitação ou, no mínimo, que a limitação "
            "seja recíproca e proporcional, com exceções para dolo e culpa "
            "grave."
        ),
        padroes=(
            r"(fornecedor|contratada|prestadora)\s+n[aã]o\s+se\s+responsabiliza",
            r"isenta?\s+de\s+(qualquer\s+)?responsabilidade",
            r"limitacao\s+de\s+responsabilidade",
            r"em\s+nenhuma\s+hipotese\s+.*responsabilizad",
            r"n[aã]o\s+garante\s+.*(resultado|disponibilidade|funcionamento)",
        ),
        agravantes=(
            r"isenta?\s+de\s+qualquer\s+responsabilidade",
            r"renuncia\s+.*(indenizacao|reparacao)",
        ),
    ),
    Regra(
        regra_id="rescisao-unilateral",
        titulo="Rescisão unilateral sem aviso ou indenização",
        risco=NivelRisco.ALTO,
        base_legal="CDC, art. 51, XI e XIII; CC, art. 473",
        explicacao=(
            "Só um dos lados pode rescindir o contrato, ou pode fazê-lo sem "
            "aviso prévio e sem indenizar a outra parte. O CDC veda a "
            "cláusula que autorize o fornecedor a rescindir unilateralmente "
            "sem as mesmas condições dadas ao consumidor."
        ),
        recomendacao=(
            "Exigir simetria: o mesmo direito de rescisão, com o mesmo "
            "aviso prévio, para os dois lados, e indenização quando a "
            "rescisão for imotivada."
        ),
        padroes=(
            r"rescindir\s+unilateralmente",
            r"rescisao\s+unilateral",
            r"rescindir\s+.*a\s+qualquer\s+tempo.*sem\s+(aviso|indenizacao|onus)",
            r"cancelar\s+.*a\s+qualquer\s+momento.*sem\s+(aviso|indenizacao)",
        ),
    ),
    Regra(
        regra_id="reajuste-unilateral",
        titulo="Reajuste unilateral de preço",
        risco=NivelRisco.MEDIO,
        risco_agravado=NivelRisco.ALTO,
        base_legal="CDC, art. 51, X e XIII; CC, art. 422",
        explicacao=(
            "O fornecedor pode alterar o preço a seu critério, sem índice "
            "objetivo e sem aviso. O CDC veda a variação do preço de maneira "
            "unilateral pelo fornecedor."
        ),
        recomendacao=(
            "Exigir índice objetivo e público (ex.: IPCA), periodicidade "
            "definida e aviso prévio mínimo de 30 dias."
        ),
        padroes=(
            r"reajuste\s+.*(a\s+criterio|unilateralmente|a\s+seu\s+exclusivo\s+criterio)",
            r"alterar\s+o\s+(preco|valor)\s+.*(a\s+qualquer\s+tempo|unilateralmente)",
            r"preco\s+poder[aá]\s+ser\s+alterado\s+.*sem\s+aviso",
        ),
        agravantes=(
            r"reajuste\s+.*sem\s+aviso",
            r"a\s+seu\s+exclusivo\s+criterio",
        ),
    ),
    Regra(
        regra_id="renuncia-direitos",
        titulo="Renúncia a direitos do consumidor",
        risco=NivelRisco.CRITICO,
        base_legal="CDC, art. 51, I e II; CC, art. 424",
        explicacao=(
            "A cláusula faz a parte renunciar a direitos garantidos por lei "
            "(reembolso, reparação, arrependimento). Direitos do consumidor "
            "são irrenunciáveis: a renúncia em contrato de adesão é nula."
        ),
        recomendacao=(
            "Pedir a remoção integral da renúncia. Se o fornecedor insistir, "
            "não assinar sem orientação jurídica."
        ),
        padroes=(
            r"renuncia\s+.*(direito|reembolso|indenizacao|arrependimento)",
            r"abre\s+m[aã]o\s+de\s+(qualquer\s+)?direito",
            r"n[aã]o\s+ter[aá]\s+direito\s+a\s+(reembolso|indenizacao|restituicao)",
        ),
    ),
    Regra(
        regra_id="arbitragem-imposta",
        titulo="Arbitragem compulsória imposta",
        risco=NivelRisco.ALTO,
        base_legal="CDC, art. 51, VII; Lei 9.307/1996, art. 4º, § 2º",
        explicacao=(
            "A cláusula impõe arbitragem e afasta o Poder Judiciário, sem "
            "que a parte mais fraca tenha escolhido isso livremente. Em "
            "contratos de adesão, a cláusula compromissória só vale se a "
            "parte aderente tomar a iniciativa ou concordar expressamente."
        ),
        recomendacao=(
            "Pedir que a arbitragem seja opcional e que o acesso ao "
            "Judiciário seja preservado, ou que a escolha seja feita em "
            "documento separado e destacado."
        ),
        padroes=(
            r"arbitragem\s+(compulsoria|obrigatoria)",
            r"renuncia\s+.*(ao\s+)?poder\s+judiciario",
            r"disputas\s+.*resolvidas\s+exclusivamente\s+por\s+arbitragem",
            r"clausula\s+compromissoria",
        ),
    ),
    Regra(
        regra_id="onus-prova-invertido",
        titulo="Inversão do ônus da prova contra o consumidor",
        risco=NivelRisco.ALTO,
        base_legal="CDC, art. 51, VI; CDC, art. 6º, VIII",
        explicacao=(
            "A cláusula inverte o ônus da prova em prejuízo do consumidor — "
            "cabe a ele provar que o fornecedor errou. O CDC veda a inversão "
            "do ônus da prova em prejuízo do consumidor."
        ),
        recomendacao=(
            "Pedir a remoção da inversão: quem deve provar a regularidade "
            "do serviço é quem o prestou."
        ),
        padroes=(
            r"[oô]nus\s+da\s+prova\s+.*(consumidor|contratante|cliente)",
            r"caber[aá]\s+ao\s+(consumidor|contratante|cliente)\s+provar",
            r"presume-se\s+.*(correto|regular|devido)",
        ),
    ),
    Regra(
        regra_id="juros-mora-abusivos",
        titulo="Juros de mora ou multa moratória acima do usual",
        risco=NivelRisco.ALTO,
        base_legal="CDC, art. 51, IV e § 1º; CC, art. 406; Lei 8.078/1990, art. 52, § 1º",
        explicacao=(
            "A cláusula prevê juros de mora ou multa moratória em patamar "
            "acima do usual (a multa moratória em relações de consumo é "
            "limitada a 2% sobre o valor da prestação, e os juros de mora "
            "usuais são de 1% ao mês)."
        ),
        recomendacao=(
            "Negociar juros de mora de 1% ao mês e multa moratória limitada "
            "a 2%, conforme o padrão das relações de consumo."
        ),
        padroes=(
            r"juros\s+de\s+mora\s+de\s+([2-9]|[1-9][0-9])\s*%\s*(ao\s+mes|a\.m\.)",
            r"multa\s+moratoria\s+de\s+([3-9]|[1-9][0-9])\s*%",
            r"juros\s+.*(5|10)\s*%\s*ao\s+mes",
        ),
    ),
    Regra(
        regra_id="alteracao-unilateral",
        titulo="Alteração unilateral das condições do contrato",
        risco=NivelRisco.ALTO,
        base_legal="CDC, art. 51, XIII; CC, art. 422",
        explicacao=(
            "O fornecedor pode mudar as condições do contrato quando quiser, "
            "sem concordância da outra parte. O CDC veda a cláusula que "
            "autorize o fornecedor a modificar unilateralmente o conteúdo "
            "ou a qualidade do contrato após sua celebração."
        ),
        recomendacao=(
            "Exigir que qualquer alteração dependa de concordância expressa "
            "por escrito das duas partes."
        ),
        padroes=(
            r"modificar\s+unilateralmente",
            r"alterar\s+.*(unilateralmente|a\s+seu\s+criterio)",
            r"reserva-se\s+o\s+direito\s+de\s+(alterar|modificar|mudar)",
        ),
    ),
    Regra(
        regra_id="confidencialidade-excessiva",
        titulo="Confidencialidade excessiva com multa alta",
        risco=NivelRisco.MEDIO,
        base_legal="CDC, art. 51, IV; CC, art. 422",
        explicacao=(
            "A cláusula impõe sigilo amplo (até sobre a existência do "
            "contrato) com multa pesada por qualquer divulgação, inclusive "
            "para buscar orientação jurídica ou denunciar ilegalidade."
        ),
        recomendacao=(
            "Pedir exceção expressa para orientação jurídica, denúncia a "
            "autoridades e cumprimento de obrigação legal, e um teto "
            "razoável para a multa."
        ),
        padroes=(
            r"confidencialidade\s+.*multa",
            r"sigilo\s+.*multa\s+de",
            r"n[aã]o\s+(poder[aá]\s+)?divulgar.*sob\s+pena\s+de\s+multa",
        ),
    ),
    Regra(
        regra_id="fidelidade-multa",
        titulo="Fidelidade com multa por cancelamento antecipado",
        risco=NivelRisco.MEDIO,
        base_legal="CDC, art. 51, IV; CC, art. 412",
        explicacao=(
            "O contrato prende o contratante por um prazo mínimo e cobra "
            "multa alta por cancelamento antecipado, sem proporcionalidade "
            "com o tempo restante."
        ),
        recomendacao=(
            "Negociar multa proporcional ao tempo restante (decrescente mês "
            "a mês) e a possibilidade de cancelamento sem multa após certo "
            "prazo."
        ),
        padroes=(
            r"fidelidade\s+de\s+\d+\s*meses",
            r"permanencia\s+minima\s+de\s+\d+\s*meses",
            r"cancelamento\s+antecipado\s+.*multa",
        ),
    ),
    Regra(
        regra_id="tacita-aceitacao",
        titulo="Aceitação tácita de alterações",
        risco=NivelRisco.MEDIO,
        base_legal="CDC, art. 51, IV; CC, art. 111",
        explicacao=(
            "O silêncio da parte é tratado como concordância com alterações "
            "de preço ou condições. O silêncio só vale como aceitação quando "
            "as circunstâncias ou os usos o autorizarem — e nunca para "
            "impor condição nova em contrato de adesão."
        ),
        recomendacao=("Exigir que toda alteração dependa de aceite expresso, nunca do silêncio."),
        padroes=(
            r"silencio\s+.*(aceitacao|concordancia|anuencia)",
            r"ausencia\s+de\s+manifestacao\s+.*(aceite|concordancia)",
            r"considerar-se-a\s+aceito",
        ),
    ),
)


def analisar_clausula(clausula: Clausula) -> list[Achado]:
    """Aplica todas as regras a uma cláusula e devolve os achados."""
    achados: list[Achado] = []
    for regra in REGRAS:
        achado = regra.analisar(clausula)
        if achado is not None:
            achados.append(achado)
    return achados


def catalogo_regras() -> list[dict[str, str]]:
    """Catálogo público das regras (usado pela demo e pela documentação)."""
    return [
        {
            "id": regra.regra_id,
            "titulo": regra.titulo,
            "risco": regra.risco.value,
            "base_legal": regra.base_legal,
        }
        for regra in REGRAS
    ]
