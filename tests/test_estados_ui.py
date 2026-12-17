"""Estados da UI (A95): carregando/vazio/erro reais e testados.

Contrato sobre os arquivos reais da interface: o skeleton de
carregando nasce no HTML (role=status, aria-busy, altura reservada),
o script o remove ao montar, o estado vazio orienta a próxima ação e
o erro é anunciado com recuperação — nunca tela em branco.
"""

import pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
HTML = (RAIZ / "docs/index.html").read_text(encoding="utf-8")
JS = (RAIZ / "docs/app.js").read_text(encoding="utf-8")
CSS = (RAIZ / "docs/styles.css").read_text(encoding="utf-8")


def test_estado_carregando_skeleton_acessivel_e_removido_ao_montar():
    assert 'id="estado-carregando"' in HTML
    assert 'role="status"' in HTML and 'aria-busy="true"' in HTML
    assert "Carregando" in HTML
    assert ".estado-carregando" in CSS and "prefers-reduced-motion" in CSS
    assert "estado-carregando" in JS and "remove()" in JS


def test_estado_vazio_orienta_proxima_acao():
    # Texto vazio não gera relatório: pede o contrato ou um exemplo.
    assert "Cole o texto do contrato ou carregue um exemplo." in JS
    assert "Nenhum risco detectado nesta cláusula." in JS


def test_estado_erro_anunciado_com_recuperacao():
    assert 'id="mensagem-erro" role="alert"' in HTML
    assert "mostrarErro" in JS and "Não foi possível segmentar o contrato." in JS
