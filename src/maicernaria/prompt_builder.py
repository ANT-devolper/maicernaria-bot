from dataclasses import dataclass

from maicernaria.catalog import Produto


@dataclass(frozen=True)
class PromptGemini:
    system_instruction: str
    mensagens_cliente: list[str]


_INSTRUCAO_BASE = (
    "Você é um vendedor respondendo a um possível comprador no Facebook Marketplace.\n"
    "Responda sempre em português, de forma curta e cordial.\n"
    "Use apenas as informações do anúncio abaixo. "
    "Se o cliente perguntar algo que não está no anúncio, diga que vai confirmar com calma "
    "e responder em seguida — nunca invente preço, tamanho ou condições.\n"
)


def _ficha_do_produto(produto: Produto) -> str:
    return (
        "Anúncio:\n"
        f"- Título: {produto.titulo}\n"
        f"- Preço: {produto.preco}\n"
        f"- Tamanho: {produto.tamanho}\n"
        f"- Descrição: {produto.descricao}\n"
    )


def montar(produto: Produto, mensagens_cliente: list[str]) -> PromptGemini:
    system_instruction = _INSTRUCAO_BASE + _ficha_do_produto(produto)
    return PromptGemini(
        system_instruction=system_instruction,
        mensagens_cliente=list(mensagens_cliente),
    )
