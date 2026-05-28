from maicernaria.catalog import Produto
from maicernaria.prompt_builder import PromptGemini, montar

PRODUTO = Produto(
    id="tenis-nike-42",
    titulo="Tênis Nike Air Max 42",
    preco="R$ 250",
    tamanho="42",
    descricao="Usado 2x, sem marcas, original com nota fiscal.",
)


def test_mensagens_cliente_passam_inalteradas() -> None:
    historico = ["está disponível?", "qual o tamanho?"]

    prompt = montar(PRODUTO, historico)

    assert isinstance(prompt, PromptGemini)
    assert prompt.mensagens_cliente == historico


def test_system_instruction_inclui_todos_os_campos_do_produto() -> None:
    prompt = montar(PRODUTO, [])

    assert PRODUTO.titulo in prompt.system_instruction
    assert PRODUTO.preco in prompt.system_instruction
    assert PRODUTO.tamanho in prompt.system_instruction
    assert PRODUTO.descricao in prompt.system_instruction


def test_system_instruction_traz_guardrail_de_nao_inventar_informacao() -> None:
    prompt = montar(PRODUTO, [])

    instrucao = prompt.system_instruction.lower()
    assert "apenas" in instrucao
    assert "informações" in instrucao or "informacoes" in instrucao
    assert "confirmar" in instrucao


def test_system_instruction_define_papel_de_vendedor_em_portugues() -> None:
    prompt = montar(PRODUTO, [])

    instrucao = prompt.system_instruction.lower()
    assert "vendedor" in instrucao
    assert "português" in instrucao or "portugues" in instrucao
