from pathlib import Path

import pytest

from maicernaria.reply_policy import EstadoConversa
from maicernaria.state_store import StateStore


@pytest.fixture
def store(tmp_path: Path) -> StateStore:
    return StateStore(tmp_path / "state.db")


def _estado(
    thread_id: str = "t1",
    produto_id: str | None = "p1",
    respostas_bot: int = 0,
    silenciado: bool = False,
) -> EstadoConversa:
    return EstadoConversa(
        thread_id=thread_id,
        produto_id=produto_id,
        respostas_bot=respostas_bot,
        silenciado=silenciado,
    )


def test_obter_thread_inexistente_retorna_none(store: StateStore) -> None:
    assert store.obter("t1") is None


def test_salvar_e_obter_retorna_o_mesmo_estado(store: StateStore) -> None:
    original = _estado(respostas_bot=2, silenciado=True)

    store.salvar(original)

    assert store.obter("t1") == original


def test_salvar_e_idempotente_para_a_mesma_thread(store: StateStore) -> None:
    store.salvar(_estado(respostas_bot=1))
    store.salvar(_estado(respostas_bot=2, silenciado=True))

    obtido = store.obter("t1")

    assert obtido is not None
    assert obtido.respostas_bot == 2
    assert obtido.silenciado is True


def test_salvar_preserva_produto_id_none(store: StateStore) -> None:
    store.salvar(_estado(produto_id=None))

    obtido = store.obter("t1")

    assert obtido is not None
    assert obtido.produto_id is None


def test_threads_diferentes_sao_independentes(store: StateStore) -> None:
    store.salvar(_estado(thread_id="t1", respostas_bot=1))
    store.salvar(_estado(thread_id="t2", respostas_bot=3, silenciado=True))

    a = store.obter("t1")
    b = store.obter("t2")

    assert a is not None and a.respostas_bot == 1 and a.silenciado is False
    assert b is not None and b.respostas_bot == 3 and b.silenciado is True


def test_bot_enviou_false_quando_nada_registrado(store: StateStore) -> None:
    assert store.bot_enviou("t1", "m1") is False


def test_registrar_envio_bot_marca_como_enviada(store: StateStore) -> None:
    store.registrar_envio_bot("t1", "m1")

    assert store.bot_enviou("t1", "m1") is True


def test_registrar_envio_bot_e_escopo_por_thread(store: StateStore) -> None:
    store.registrar_envio_bot("t1", "m1")

    assert store.bot_enviou("t2", "m1") is False


def test_persistencia_atraves_de_reabertura(tmp_path: Path) -> None:
    caminho = tmp_path / "state.db"

    store_a = StateStore(caminho)
    store_a.salvar(_estado(respostas_bot=2))
    store_a.registrar_envio_bot("t1", "m1")

    store_b = StateStore(caminho)

    obtido = store_b.obter("t1")
    assert obtido is not None and obtido.respostas_bot == 2
    assert store_b.bot_enviou("t1", "m1") is True
