import json
from pathlib import Path

from maicernaria.catalog import Produto, buscar_por_titulo, carregar


def test_carregar_arquivo_vazio_retorna_lista_vazia(tmp_path: Path) -> None:
    arquivo = tmp_path / "catalog.json"
    arquivo.write_text("[]", encoding="utf-8")

    assert carregar(arquivo) == []


def test_carregar_um_produto(tmp_path: Path) -> None:
    arquivo = tmp_path / "catalog.json"
    arquivo.write_text(
        json.dumps(
            [
                {
                    "id": "tenis-nike-42",
                    "titulo": "Tênis Nike Air Max 42",
                    "preco": "R$ 250",
                    "tamanho": "42",
                    "descricao": "Usado 2x, sem marcas.",
                }
            ]
        ),
        encoding="utf-8",
    )

    produtos = carregar(arquivo)

    assert produtos == [
        Produto(
            id="tenis-nike-42",
            titulo="Tênis Nike Air Max 42",
            preco="R$ 250",
            tamanho="42",
            descricao="Usado 2x, sem marcas.",
        )
    ]


def test_buscar_por_titulo_retorna_none_quando_nao_encontra() -> None:
    produtos = [
        Produto(
            id="x",
            titulo="Camisa Azul",
            preco="R$ 30",
            tamanho="M",
            descricao="...",
        )
    ]

    assert buscar_por_titulo(produtos, "Tênis Nike Air Max 42") is None


def test_buscar_por_titulo_retorna_produto_quando_titulo_bate_exato() -> None:
    alvo = Produto(
        id="tenis-nike-42",
        titulo="Tênis Nike Air Max 42",
        preco="R$ 250",
        tamanho="42",
        descricao="...",
    )
    produtos = [
        Produto(id="x", titulo="Camisa Azul", preco="R$ 30", tamanho="M", descricao="..."),
        alvo,
    ]

    assert buscar_por_titulo(produtos, "Tênis Nike Air Max 42") is alvo


def test_buscar_por_titulo_e_case_sensitive() -> None:
    produtos = [
        Produto(
            id="tenis-nike-42",
            titulo="Tênis Nike Air Max 42",
            preco="R$ 250",
            tamanho="42",
            descricao="...",
        )
    ]

    assert buscar_por_titulo(produtos, "tênis nike air max 42") is None
