from dataclasses import dataclass, field

from maicernaria.catalog import Produto
from maicernaria.gemini_client import GeminiResposta
from maicernaria.prompt_builder import PromptGemini, montar

PRODUTO = Produto(
    id="x",
    titulo="Produto X",
    preco="R$ 10",
    tamanho="M",
    descricao="desc",
)


@dataclass
class _SpyGerador:
    retorno: str = "resposta gerada"
    modelo: str | None = None
    contents: list[str] = field(default_factory=list)
    system_instruction: str | None = None

    def __call__(self, modelo: str, contents: list[str], system_instruction: str) -> str:
        self.modelo = modelo
        self.contents = contents
        self.system_instruction = system_instruction
        return self.retorno


def test_gerar_usa_o_modelo_configurado() -> None:
    spy = _SpyGerador()
    cliente = GeminiResposta(gerar_conteudo=spy, model="gemini-9-ultra")

    cliente.gerar(montar(PRODUTO, ["oi"]))

    assert spy.modelo == "gemini-9-ultra"


def test_gerar_passa_mensagens_do_cliente_como_contents() -> None:
    spy = _SpyGerador()
    cliente = GeminiResposta(gerar_conteudo=spy)

    cliente.gerar(montar(PRODUTO, ["está disponível?", "qual o preço?"]))

    assert spy.contents == ["está disponível?", "qual o preço?"]


def test_gerar_passa_system_instruction_do_prompt() -> None:
    spy = _SpyGerador()
    cliente = GeminiResposta(gerar_conteudo=spy)
    prompt = montar(PRODUTO, [])

    cliente.gerar(prompt)

    assert spy.system_instruction == prompt.system_instruction


def test_gerar_retorna_o_texto_produzido_pelo_gerador() -> None:
    spy = _SpyGerador(retorno="está sim, disponível!")
    cliente = GeminiResposta(gerar_conteudo=spy)

    resposta = cliente.gerar(montar(PRODUTO, ["disponível?"]))

    assert resposta == "está sim, disponível!"


def test_modelo_padrao_e_gemini_2_5_flash() -> None:
    spy = _SpyGerador()
    cliente = GeminiResposta(gerar_conteudo=spy)

    cliente.gerar(PromptGemini(system_instruction="", mensagens_cliente=[]))

    assert spy.modelo == "gemini-2.5-flash"
