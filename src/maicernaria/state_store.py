import sqlite3
from pathlib import Path

from maicernaria.reply_policy import EstadoConversa

_SCHEMA = """
CREATE TABLE IF NOT EXISTS conversas (
    thread_id      TEXT PRIMARY KEY,
    produto_id     TEXT,
    respostas_bot  INTEGER NOT NULL,
    silenciado     INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS mensagens_bot (
    thread_id   TEXT NOT NULL,
    mensagem_id TEXT NOT NULL,
    PRIMARY KEY (thread_id, mensagem_id)
);
"""


class StateStore:
    def __init__(self, path: Path) -> None:
        self._conn = sqlite3.connect(path)
        self._conn.executescript(_SCHEMA)
        self._conn.commit()

    def obter(self, thread_id: str) -> EstadoConversa | None:
        row = self._conn.execute(
            "SELECT thread_id, produto_id, respostas_bot, silenciado "
            "FROM conversas WHERE thread_id = ?",
            (thread_id,),
        ).fetchone()
        if row is None:
            return None
        return EstadoConversa(
            thread_id=row[0],
            produto_id=row[1],
            respostas_bot=row[2],
            silenciado=bool(row[3]),
        )

    def salvar(self, estado: EstadoConversa) -> None:
        self._conn.execute(
            "INSERT INTO conversas (thread_id, produto_id, respostas_bot, silenciado) "
            "VALUES (?, ?, ?, ?) "
            "ON CONFLICT(thread_id) DO UPDATE SET "
            "produto_id = excluded.produto_id, "
            "respostas_bot = excluded.respostas_bot, "
            "silenciado = excluded.silenciado",
            (
                estado.thread_id,
                estado.produto_id,
                estado.respostas_bot,
                int(estado.silenciado),
            ),
        )
        self._conn.commit()

    def registrar_envio_bot(self, thread_id: str, mensagem_id: str) -> None:
        self._conn.execute(
            "INSERT OR IGNORE INTO mensagens_bot (thread_id, mensagem_id) VALUES (?, ?)",
            (thread_id, mensagem_id),
        )
        self._conn.commit()

    def bot_enviou(self, thread_id: str, mensagem_id: str) -> bool:
        row = self._conn.execute(
            "SELECT 1 FROM mensagens_bot WHERE thread_id = ? AND mensagem_id = ?",
            (thread_id, mensagem_id),
        ).fetchone()
        return row is not None
