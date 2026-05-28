# maicernaria-bot

Bot que responde automaticamente as primeiras mensagens de compradores no Facebook
Marketplace. Quando alguém pergunta "está disponível?", "qual o tamanho?", "qual o
preço?", o bot busca a informação no seu catálogo de anúncios e responde via Gemini.

## A ideia

Você cansou de repetir as mesmas perguntas no Messenger. O bot:

- Lê as conversas pendentes no Messenger web (perfil persistente do Playwright logado
  na sua conta).
- Casa o título do anúncio que aparece no topo da thread com um item do seu
  `catalog.json`.
- Gera uma resposta com o Gemini usando **apenas** os campos do anúncio — preço,
  tamanho, descrição. Se o cliente perguntar algo fora disso, o bot diz que vai
  confirmar e não inventa.
- Para sozinho depois de **3 respostas por conversa**.
- Para na hora se você mesmo enviar uma mensagem manual na thread. A partir daí
  silêncio total naquela conversa.

## Estado atual

Núcleo do projeto pronto e testado ponta-a-ponta com fakes:

- catálogo JSON, builder de prompt, política de resposta (cap de 3),
  store SQLite, wrapper do Gemini e orchestrator integrando tudo.
- `FakeMessengerIO` para E2E sem tocar no Messenger real.
- A implementação Playwright real (`PlaywrightMessenger`) ainda **não foi escrita**:
  os seletores precisam ser calibrados contra o DOM real do Messenger numa sessão
  com você. Sem isso, qualquer fixture HTML seria circular e enganoso.

Veja a seção *Project Status* do `CLAUDE.md` para o que ficou decidido e o que vem
a seguir.

## Stack

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) para dependências e ambiente virtual.
- [google-genai](https://pypi.org/project/google-genai/) para falar com o Gemini.
- [Playwright](https://playwright.dev/python/) para a futura automação do Messenger.
- SQLite (stdlib) para o estado.
- `pytest` para a pirâmide de testes, `ruff` para lint e format, `mypy` em modo
  strict.

## Como rodar

> Pré-requisitos: `uv` instalado, e uma chave do Gemini quando for usar a
> integração real.

```bash
uv sync                        # cria o .venv e instala tudo
uv run playwright install      # baixa os navegadores (necessário no futuro)
```

Editar `catalog.json` com seus anúncios (veja o template no fim deste README).

> O CLI/entry-point que dispara o loop ainda não foi escrito — o orchestrator
> hoje só é exercitado pelos testes E2E. Próximo passo: calibrar Playwright e
> empacotar o `passo()` num loop com delay.

## Como rodar os testes

```bash
uv run pytest                                  # unit + integração (gemini real fica skipped) + e2e
uv run pytest tests/unit                       # só unit
uv run pytest tests/e2e                        # só e2e (com fakes)
RUN_REAL_GEMINI=1 GEMINI_API_KEY=... uv run pytest tests/integration   # bate na API real
```

E os gates de qualidade exigidos pelo `CLAUDE.md`:

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy src tests
```

## Estrutura do `catalog.json`

```json
[
  {
    "id": "tenis-nike-42",
    "titulo": "Tênis Nike Air Max 42",
    "preco": "R$ 250",
    "tamanho": "42",
    "descricao": "Usado 2x, sem marcas, original com nota fiscal."
  }
]
```

O `titulo` precisa bater **exatamente** com o que aparece no card do anúncio no
topo da thread do Messenger. Se nada bater, o bot não responde aquela conversa.
