from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class MensagemRecebida:
    mensagem_id: str
    texto: str
    eh_do_vendedor: bool


@dataclass(frozen=True)
class Thread:
    thread_id: str
    titulo_anuncio: str
    mensagens: tuple[MensagemRecebida, ...]


class MessengerIO(Protocol):
    def listar_threads_pendentes(self) -> list[Thread]: ...

    def enviar(self, thread_id: str, texto: str) -> str: ...
