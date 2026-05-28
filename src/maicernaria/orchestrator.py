import dataclasses
from pathlib import Path

from maicernaria import catalog, prompt_builder, reply_policy
from maicernaria.catalog import Produto
from maicernaria.gemini_client import GeradorDeResposta
from maicernaria.messenger_io import MessengerIO, Thread
from maicernaria.reply_policy import EstadoConversa
from maicernaria.state_store import StateStore


class Orchestrator:
    def __init__(
        self,
        catalog_path: Path,
        store: StateStore,
        messenger: MessengerIO,
        gerador: GeradorDeResposta,
    ) -> None:
        self._produtos = catalog.carregar(catalog_path)
        self._store = store
        self._messenger = messenger
        self._gerador = gerador

    def passo(self) -> None:
        for thread in self._messenger.listar_threads_pendentes():
            self._processar(thread)

    def _processar(self, thread: Thread) -> None:
        produto = catalog.buscar_por_titulo(self._produtos, thread.titulo_anuncio)
        if produto is None:
            return

        if not thread.mensagens or thread.mensagens[-1].eh_do_vendedor:
            return

        estado = self._store.obter(thread.thread_id) or _estado_inicial(thread, produto)

        if self._usuario_assumiu(thread, estado):
            self._store.salvar(dataclasses.replace(estado, silenciado=True))
            return

        if not reply_policy.deve_responder(estado):
            return

        mensagens_cliente = [m.texto for m in thread.mensagens if not m.eh_do_vendedor]
        prompt = prompt_builder.montar(produto, mensagens_cliente)
        resposta = self._gerador.gerar(prompt)
        mensagem_id = self._messenger.enviar(thread.thread_id, resposta)
        self._store.registrar_envio_bot(thread.thread_id, mensagem_id)
        self._store.salvar(reply_policy.marcar_resposta_enviada(estado))

    def _usuario_assumiu(self, thread: Thread, estado: EstadoConversa) -> bool:
        mensagens_vendedor = [m for m in thread.mensagens if m.eh_do_vendedor]
        if not mensagens_vendedor:
            return False
        ultima = mensagens_vendedor[-1]
        return not self._store.bot_enviou(estado.thread_id, ultima.mensagem_id)


def _estado_inicial(thread: Thread, produto: Produto) -> EstadoConversa:
    return EstadoConversa(
        thread_id=thread.thread_id,
        produto_id=produto.id,
        respostas_bot=0,
        silenciado=False,
    )
