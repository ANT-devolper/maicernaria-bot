import dataclasses

from maicernaria.messenger_io import MensagemRecebida, Thread


class FakeMessengerIO:
    def __init__(self, threads: list[Thread]) -> None:
        self._threads: dict[str, Thread] = {t.thread_id: t for t in threads}
        self._contador_envio = 0

    def listar_threads_pendentes(self) -> list[Thread]:
        return list(self._threads.values())

    def enviar(self, thread_id: str, texto: str) -> str:
        if thread_id not in self._threads:
            raise KeyError(thread_id)
        self._contador_envio += 1
        mensagem_id = f"bot-{self._contador_envio}"
        self._anexar(thread_id, MensagemRecebida(mensagem_id, texto, eh_do_vendedor=True))
        return mensagem_id

    def adicionar_mensagem_do_cliente(self, thread_id: str, texto: str, mensagem_id: str) -> None:
        if thread_id not in self._threads:
            raise KeyError(thread_id)
        self._anexar(thread_id, MensagemRecebida(mensagem_id, texto, eh_do_vendedor=False))

    def adicionar_mensagem_do_vendedor_manualmente(
        self, thread_id: str, texto: str, mensagem_id: str
    ) -> None:
        if thread_id not in self._threads:
            raise KeyError(thread_id)
        self._anexar(thread_id, MensagemRecebida(mensagem_id, texto, eh_do_vendedor=True))

    def _anexar(self, thread_id: str, mensagem: MensagemRecebida) -> None:
        antiga = self._threads[thread_id]
        self._threads[thread_id] = dataclasses.replace(
            antiga, mensagens=(*antiga.mensagens, mensagem)
        )
