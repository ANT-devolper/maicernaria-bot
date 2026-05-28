import os

import pytest

from maicernaria.catalog import Produto
from maicernaria.gemini_client import criar_via_google_genai
from maicernaria.prompt_builder import montar

pytestmark = pytest.mark.skipif(
    os.environ.get("RUN_REAL_GEMINI") != "1",
    reason="set RUN_REAL_GEMINI=1 and GEMINI_API_KEY to run against the live API",
)


def test_chamada_real_a_gemini_retorna_texto_nao_vazio() -> None:
    api_key = os.environ.get("GEMINI_API_KEY")
    assert api_key, "GEMINI_API_KEY must be set when RUN_REAL_GEMINI=1"

    cliente = criar_via_google_genai(api_key=api_key)

    produto = Produto(
        id="tenis-nike-42",
        titulo="Tênis Nike Air Max 42",
        preco="R$ 250",
        tamanho="42",
        descricao="Usado 2x, sem marcas, original com nota fiscal.",
    )
    resposta = cliente.gerar(montar(produto, ["está disponível?"]))

    assert resposta.strip() != ""
