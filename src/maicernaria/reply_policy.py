import dataclasses
from dataclasses import dataclass

LIMITE_RESPOSTAS_BOT = 3


@dataclass(frozen=True)
class EstadoConversa:
    thread_id: str
    produto_id: str | None
    respostas_bot: int
    silenciado: bool


def deve_responder(estado: EstadoConversa) -> bool:
    if estado.silenciado:
        return False
    return estado.respostas_bot < LIMITE_RESPOSTAS_BOT


def marcar_resposta_enviada(estado: EstadoConversa) -> EstadoConversa:
    return dataclasses.replace(estado, respostas_bot=estado.respostas_bot + 1)
