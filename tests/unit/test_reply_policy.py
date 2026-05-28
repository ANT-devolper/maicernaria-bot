from maicernaria.reply_policy import (
    LIMITE_RESPOSTAS_BOT,
    EstadoConversa,
    deve_responder,
    marcar_resposta_enviada,
)


def _estado(respostas_bot: int = 0, silenciado: bool = False) -> EstadoConversa:
    return EstadoConversa(
        thread_id="t1",
        produto_id="p1",
        respostas_bot=respostas_bot,
        silenciado=silenciado,
    )


def test_responde_quando_contador_zerado_e_nao_silenciado() -> None:
    assert deve_responder(_estado()) is True


def test_nao_responde_quando_silenciado() -> None:
    assert deve_responder(_estado(silenciado=True)) is False


def test_nao_responde_quando_atingiu_o_limite() -> None:
    assert deve_responder(_estado(respostas_bot=LIMITE_RESPOSTAS_BOT)) is False


def test_responde_no_limite_menos_um() -> None:
    assert deve_responder(_estado(respostas_bot=LIMITE_RESPOSTAS_BOT - 1)) is True


def test_marcar_resposta_incrementa_contador() -> None:
    antes = _estado(respostas_bot=1)
    depois = marcar_resposta_enviada(antes)

    assert depois.respostas_bot == 2


def test_marcar_resposta_nao_muda_outros_campos() -> None:
    antes = _estado(respostas_bot=1)
    depois = marcar_resposta_enviada(antes)

    assert depois.thread_id == antes.thread_id
    assert depois.produto_id == antes.produto_id
    assert depois.silenciado == antes.silenciado


def test_marcar_resposta_retorna_nova_instancia() -> None:
    antes = _estado()
    depois = marcar_resposta_enviada(antes)

    assert depois is not antes
    assert antes.respostas_bot == 0
