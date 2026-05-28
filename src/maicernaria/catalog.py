import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Produto:
    id: str
    titulo: str
    preco: str
    tamanho: str
    descricao: str


def carregar(path: Path) -> list[Produto]:
    dados = json.loads(path.read_text(encoding="utf-8"))
    return [Produto(**item) for item in dados]


def buscar_por_titulo(produtos: list[Produto], titulo: str) -> Produto | None:
    for produto in produtos:
        if produto.titulo == titulo:
            return produto
    return None
