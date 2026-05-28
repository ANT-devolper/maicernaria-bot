import json
from pathlib import Path

import pytest

from maicernaria.messenger_io import MensagemRecebida, Thread
from maicernaria.orchestrator import Orchestrator
from maicernaria.prompt_builder import PromptGemini
from maicernaria.state_store import StateStore
from tests.fakes.messenger import FakeMessengerIO


@pytest.fixture
def catalog_path(tmp_path: Path) -> Path:
    arquivo = tmp_path / "catalog.json"
    arquivo.write_text(
        json.dumps(
            [
                {
                    "id": "tenis-nike-42",
                    "titulo": "Tênis Nike Air Max 42",
                    "preco": "R$ 250",
                    "tamanho": "42",
                    "descricao": "Usado 2x, sem marcas, original com nota fiscal.",
                }
            ]
        ),
        encoding="utf-8",
    )
    return arquivo


@pytest.fixture
def store(tmp_path: Path) -> StateStore:
    return StateStore(tmp_path / "state.db")


class _GeradorFake:
    def __init__(self, retorno: str = "resposta padrão") -> None:
        self.retorno = retorno
        self.chamadas = 0

    def gerar(self, prompt: PromptGemini) -> str:
        self.chamadas += 1
        return f"{self.retorno} #{self.chamadas}"


def _thread_com_pergunta(
    thread_id: str = "t1",
    titulo: str = "Tênis Nike Air Max 42",
) -> Thread:
    return Thread(
        thread_id=thread_id,
        titulo_anuncio=titulo,
        mensagens=(MensagemRecebida("c1", "está disponível?", eh_do_vendedor=False),),
    )


def test_responde_a_primeira_mensagem_do_cliente(catalog_path: Path, store: StateStore) -> None:
    messenger = FakeMessengerIO([_thread_com_pergunta()])
    gerador = _GeradorFake(retorno="está disponível sim!")
    orch = Orchestrator(catalog_path, store, messenger, gerador)

    orch.passo()

    [thread] = messenger.listar_threads_pendentes()
    assert thread.mensagens[-1].texto == "está disponível sim! #1"
    assert thread.mensagens[-1].eh_do_vendedor is True
    estado = store.obter("t1")
    assert estado is not None
    assert estado.respostas_bot == 1
    assert estado.silenciado is False


def test_nao_responde_em_iteracao_sem_nova_mensagem_do_cliente(
    catalog_path: Path, store: StateStore
) -> None:
    messenger = FakeMessengerIO([_thread_com_pergunta()])
    gerador = _GeradorFake()
    orch = Orchestrator(catalog_path, store, messenger, gerador)

    orch.passo()
    orch.passo()
    orch.passo()

    assert gerador.chamadas == 1


def test_para_apos_tres_respostas(catalog_path: Path, store: StateStore) -> None:
    messenger = FakeMessengerIO([_thread_com_pergunta()])
    gerador = _GeradorFake()
    orch = Orchestrator(catalog_path, store, messenger, gerador)

    orch.passo()
    messenger.adicionar_mensagem_do_cliente("t1", "qual o tamanho?", mensagem_id="c2")
    orch.passo()
    messenger.adicionar_mensagem_do_cliente("t1", "topa R$ 200?", mensagem_id="c3")
    orch.passo()
    messenger.adicionar_mensagem_do_cliente("t1", "e aí?", mensagem_id="c4")
    orch.passo()

    assert gerador.chamadas == 3
    estado = store.obter("t1")
    assert estado is not None
    assert estado.respostas_bot == 3


def test_silencia_quando_voce_responde_manualmente(catalog_path: Path, store: StateStore) -> None:
    messenger = FakeMessengerIO([_thread_com_pergunta()])
    gerador = _GeradorFake()
    orch = Orchestrator(catalog_path, store, messenger, gerador)

    orch.passo()
    messenger.adicionar_mensagem_do_vendedor_manualmente(
        "t1", "oi, eu mesmo respondendo", mensagem_id="manual-1"
    )
    messenger.adicionar_mensagem_do_cliente("t1", "ainda disponível?", mensagem_id="c2")
    orch.passo()
    messenger.adicionar_mensagem_do_cliente("t1", "alô?", mensagem_id="c3")
    orch.passo()

    assert gerador.chamadas == 1
    estado = store.obter("t1")
    assert estado is not None
    assert estado.silenciado is True


def test_ignora_thread_sem_produto_correspondente(catalog_path: Path, store: StateStore) -> None:
    desconhecida = Thread(
        thread_id="tx",
        titulo_anuncio="Produto que não existe no catálogo",
        mensagens=(MensagemRecebida("c1", "oi", eh_do_vendedor=False),),
    )
    messenger = FakeMessengerIO([desconhecida])
    gerador = _GeradorFake()
    orch = Orchestrator(catalog_path, store, messenger, gerador)

    orch.passo()

    assert gerador.chamadas == 0
    assert store.obter("tx") is None


def test_multiplas_threads_sao_processadas_independentes(
    catalog_path: Path, tmp_path: Path
) -> None:
    arquivo = tmp_path / "catalog2.json"
    arquivo.write_text(
        json.dumps(
            [
                {
                    "id": "tenis-nike-42",
                    "titulo": "Tênis Nike Air Max 42",
                    "preco": "R$ 250",
                    "tamanho": "42",
                    "descricao": "Usado 2x.",
                },
                {
                    "id": "camisa-azul-m",
                    "titulo": "Camisa Azul Tamanho M",
                    "preco": "R$ 30",
                    "tamanho": "M",
                    "descricao": "Nova.",
                },
            ]
        ),
        encoding="utf-8",
    )
    store = StateStore(tmp_path / "state.db")
    messenger = FakeMessengerIO(
        [
            _thread_com_pergunta(thread_id="t1", titulo="Tênis Nike Air Max 42"),
            _thread_com_pergunta(thread_id="t2", titulo="Camisa Azul Tamanho M"),
        ]
    )
    gerador = _GeradorFake()
    orch = Orchestrator(arquivo, store, messenger, gerador)

    orch.passo()

    estado_a = store.obter("t1")
    estado_b = store.obter("t2")
    assert estado_a is not None and estado_a.respostas_bot == 1
    assert estado_b is not None and estado_b.respostas_bot == 1
    assert estado_a.produto_id == "tenis-nike-42"
    assert estado_b.produto_id == "camisa-azul-m"
