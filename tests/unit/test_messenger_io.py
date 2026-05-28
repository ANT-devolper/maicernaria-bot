import pytest

from maicernaria.messenger_io import MensagemRecebida, Thread
from tests.fakes.messenger import FakeMessengerIO


def _thread(thread_id: str = "t1", titulo: str = "Tênis Nike Air Max 42") -> Thread:
    return Thread(
        thread_id=thread_id,
        titulo_anuncio=titulo,
        mensagens=(MensagemRecebida(mensagem_id="m0", texto="oi", eh_do_vendedor=False),),
    )


def test_listar_threads_pendentes_retorna_o_que_foi_pre_configurado() -> None:
    a, b = _thread("t1"), _thread("t2", titulo="Camisa Azul")
    fake = FakeMessengerIO(threads=[a, b])

    assert fake.listar_threads_pendentes() == [a, b]


def test_enviar_adiciona_mensagem_do_vendedor_na_thread() -> None:
    fake = FakeMessengerIO(threads=[_thread()])

    fake.enviar("t1", "está disponível sim!")

    [thread] = fake.listar_threads_pendentes()
    ultima = thread.mensagens[-1]
    assert ultima.texto == "está disponível sim!"
    assert ultima.eh_do_vendedor is True


def test_enviar_retorna_mensagem_id_unico_por_envio() -> None:
    fake = FakeMessengerIO(threads=[_thread("t1"), _thread("t2")])

    id_a = fake.enviar("t1", "primeira")
    id_b = fake.enviar("t1", "segunda")
    id_c = fake.enviar("t2", "outra thread")

    assert len({id_a, id_b, id_c}) == 3


def test_enviar_para_thread_inexistente_levanta() -> None:
    fake = FakeMessengerIO(threads=[])

    with pytest.raises(KeyError):
        fake.enviar("t-fantasma", "oi")


def test_adicionar_mensagem_do_cliente_aparece_em_listar() -> None:
    fake = FakeMessengerIO(threads=[_thread()])

    fake.adicionar_mensagem_do_cliente("t1", "qual o preço?", mensagem_id="m1")

    [thread] = fake.listar_threads_pendentes()
    nova = thread.mensagens[-1]
    assert nova.texto == "qual o preço?"
    assert nova.eh_do_vendedor is False
    assert nova.mensagem_id == "m1"
