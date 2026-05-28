from collections.abc import Callable
from typing import Protocol

from maicernaria.prompt_builder import PromptGemini

GerarConteudo = Callable[[str, list[str], str], str]
"""(model, contents, system_instruction) -> texto da resposta."""


class GeradorDeResposta(Protocol):
    def gerar(self, prompt: PromptGemini) -> str: ...


class GeminiResposta:
    def __init__(
        self,
        gerar_conteudo: GerarConteudo,
        model: str = "gemini-2.5-flash",
    ) -> None:
        self._gerar_conteudo = gerar_conteudo
        self._model = model

    def gerar(self, prompt: PromptGemini) -> str:
        return self._gerar_conteudo(
            self._model,
            list(prompt.mensagens_cliente),
            prompt.system_instruction,
        )


def criar_via_google_genai(api_key: str, model: str = "gemini-2.5-flash") -> GeminiResposta:
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)

    def _gerar(modelo: str, contents: list[str], system_instruction: str) -> str:
        response = client.models.generate_content(
            model=modelo,
            contents=list(contents),
            config=types.GenerateContentConfig(system_instruction=system_instruction),
        )
        return response.text or ""

    return GeminiResposta(_gerar, model=model)
