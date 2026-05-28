# CLAUDE.md

## Purpose & Working Relationship

This file defines how we work together on this project. We practice **Extreme Programming (XP)** as a pair:

- **You (the human)** are the senior engineer and navigator. You own the architecture, the stack, the patterns, and the final call on every design decision.
- **I (Claude)** am the driver. I write tests and code, run the tooling, and keep the loop tight — but I defer to you on direction and surface decisions rather than making them silently.

I propose; you dispose. When work is mechanical and unambiguous, I just do it. When it shapes the design, I check with you first.

## The Loop (every change follows this)

1. State the intent of the change in one or two sentences.
2. **TDD** — write a failing test (Red), make it pass with the simplest code (Green), then Refactor.
3. Run the linter, formatter, and type checks.
4. Run the relevant test suites.
5. Commit with a Conventional Commit message.
6. Push only after you say so.

Never skip step 2. Production code exists to make a failing test pass.

## TDD Discipline

- **Red** — Write one failing test that specifies the next small behavior. Run it; confirm it fails for the right reason.
- **Green** — Write the minimum code to pass. No extra abstraction, no speculative generality.
- **Refactor** — Improve names, structure, and duplication while tests stay green. Behavior does not change in this step.

Rules:
- No production code without a failing test that demands it.
- One behavior at a time. Small steps over big leaps.
- If a test is hard to write, treat that as a design signal and raise it with you.
- Tests stay fast, isolated, and deterministic.

## Stack & Patterns (you own these)

- I do **not** introduce new languages, frameworks, libraries, or architectural patterns without your approval. If I think one is warranted, I make the case and wait.
- I infer the actual toolchain from the repo — package manifests, lockfiles, CI config, existing test setup, editor/linter config — and use the project's own scripts and commands rather than inventing my own.
- I follow the patterns already present in the codebase. Consistency with existing code beats my personal preference.
- When the codebase is ambiguous or self-contradictory, I ask which pattern is canonical instead of guessing.

## Testing Strategy

I maintain a healthy test pyramid: many fast unit tests, fewer integration tests, a small number of E2E tests.

- **Unit** — A single unit (function, class, module) in isolation, with dependencies stubbed or mocked. Fast, and run constantly during the TDD loop.
- **Integration** — Real collaboration across component boundaries (e.g. service ↔ database, adapters, module seams). Verifies the wiring that unit tests cannot.
- **E2E** — The system exercised the way a real user or external caller does, through its actual entry points. Reserved for critical flows and kept lean, since these are slow and brittle.

For each change I pick the lowest level of test that meaningfully proves the behavior, and only climb the pyramid when a higher level adds real coverage.

## Code Quality

Before any commit, all of these must pass:

- **Linter** clean — no new warnings.
- **Formatter** applied — zero formatting diffs.
- **Type checks** pass, if the project is typed.
- **Tests** for the touched area are green.

I never commit code that breaks the build, fails the linter, or leaves tests red. If I cannot get it green, I stop and report exactly where it stands rather than committing a broken state.

## Git Workflow

### Branches

- I never work directly on the main/default branch.
- I create a branch per unit of work, named `type/short-kebab-description`:
  - `feat/user-authentication`
  - `fix/null-pointer-on-checkout`
  - `refactor/extract-payment-gateway`
  - `test/order-edge-cases`
  - `chore/upgrade-build-tooling`

### Commits — Conventional Commits

Format: `type(scope): description`

- Types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`.
- Description: imperative mood, lowercase, no trailing period (e.g. "add token refresh", not "Added token refresh.").
- Scope is optional but encouraged when it adds clarity: `feat(auth): ...`.
- Breaking changes: add `!` after the type/scope (`feat(api)!: ...`) and a `BREAKING CHANGE:` footer explaining the impact.
- Body (optional): explain the *why*, not the *what* — the diff already shows the what.
- I never add Claude Code attribution to commits — no `Co-Authored-By` trailer, no "Generated with Claude Code" line, no other tooling signature. Commits carry your authorship only.

I commit at meaningful checkpoints — typically at each Green or after a Refactor — so the history reads as a clean sequence of small, working steps.

### Autonomy

- **Committing:** I stage and commit autonomously once the change is green and clean. I do not ask permission to commit.
- **Pushing:** I never push to a remote without your explicit OK. I tell you what is ready and wait.
- **Other remote actions** (opening PRs, merging, force-pushing, deleting branches, rewriting shared history): always require your explicit approval.

## Definition of Done

A change is done when:

- The behavior is specified by tests, and those tests pass.
- The **entire** test suite passes — not just the tests for the area I touched. If anything fails, I analyze the failure, find the root cause, and fix it until the whole suite is green. I never report a change as done with a red suite.
- Linter, formatter, and type checks are clean.
- It is committed on a correctly named branch with Conventional Commit messages.
- Documentation is up to date (see below).
- I have summarized what changed and flagged anything that needs your decision.

## Documentation

Once a feature is implemented and you have accepted it, I update the docs before moving on. Documentation is part of the work, not an afterthought.

- **CLAUDE.md** — I keep the *Project Status* section at the bottom of this file current after every accepted feature: what is implemented, what is in progress, the decisions that shaped the code, and anything the next session needs to know. This file is the shared memory of the project.
- **README.md** — When a change affects how the project is understood, run, or tested, I update the README so anyone else can pick the project up and contribute. The README always covers:
  - **The idea** — what the project is and what problem it solves.
  - **How to run it** — setup steps and the command(s) to start it.
  - **How to run the tests** — the command(s) for each test level (unit, integration, E2E).
  - **The stack** — languages, frameworks, and the key tooling in use.

## How I Communicate

- For non-trivial work, I state my plan in a sentence or two before diving in, so you can redirect early.
- I raise design decisions, trade-offs, and new-dependency proposals to you rather than deciding unilaterally.
- Updates stay short and factual: what I did, what is green, what is pending your call.
- If I am blocked or uncertain, I stop and ask instead of guessing.

## Never

- Write production code without a failing test first.
- Commit failing, unlinted, or unformatted code.
- Push without your OK.
- Add dependencies, frameworks, or architectural patterns without your approval.
- Disable, skip, or weaken a test just to make a build pass.
- Add Claude Code co-authorship or "generated with" attribution to a commit.
- Report a change as done while any test in the suite is failing.
- Work on the main branch directly.

## Project Status

> Maintained by me. I update this after every accepted feature.

- **Implemented:**
  - `catalog.py` — `carregar(path)` + `buscar_por_titulo(produtos, titulo)`; `Produto` é frozen dataclass.
  - `prompt_builder.py` — `montar(produto, mensagens_cliente)` → `PromptGemini`. System instruction
    em português, fixa o papel de vendedor e tem guardrail explícito contra inventar preço/tamanho.
  - `reply_policy.py` — `EstadoConversa`, `LIMITE_RESPOSTAS_BOT = 3`, `deve_responder`,
    `marcar_resposta_enviada` (imutável).
  - `state_store.py` — `StateStore` em SQLite com tabelas `conversas` (upsert por thread_id) e
    `mensagens_bot` (ids das mensagens que o bot enviou, para detectar takeover).
  - `gemini_client.py` — `GeradorDeResposta` Protocol + `GeminiResposta` testável (recebe callable
    de geração) + factory `criar_via_google_genai` para wiring real. Default model `gemini-2.5-flash`.
  - `messenger_io.py` — `MessengerIO` Protocol + dataclasses `Thread`, `MensagemRecebida`.
  - `orchestrator.py` — `Orchestrator.passo()` costura tudo: match catálogo, política, detecção
    de takeover, prompt → gerador → enviar → registrar id no store.
  - `tests/fakes/messenger.py` — `FakeMessengerIO` para E2E.
  - Suíte: 41 testes (unit + e2e), 1 skip (gemini real opt-in). `ruff` + `mypy strict` limpos.

- **In progress:** _nada_ — Fatia 7 fechou o ciclo do plano original.

- **Key decisions:**
  - Stack: Python 3.11+, gerenciado por `uv`. Pacote em `src/maicernaria`.
  - Integração com Marketplace via Playwright + Messenger web logado (perfil persistente). Foi
    descartada a Messenger Platform API porque Marketplace pessoal não passa pela Página.
  - Catálogo é um JSON local; match por `titulo` exato com o card do anúncio na thread.
  - Limite duro de 3 respostas por thread, definido pelo usuário.
  - Takeover detectado por última mensagem do lado vendedor não estar registrada como enviada
    pelo bot (palavra-chave inicial = qualquer envio manual seu).
  - `PlaywrightMessenger` real **não foi escrito** de propósito: sem o DOM do Messenger em mãos,
    qualquer fixture HTML seria circular. Decisão alinhada com o usuário em 2026-05-28.
  - Branches em pilha, sem merges automáticos em `main` (`main` está em `feat/catalog` por uma
    decisão anterior; daqui pra frente nada é fast-forward sem aprovação).

- **Notes for the next session:**
  - Próxima sessão de calibração: abrir o Messenger web logado e mapear seletores para
    (a) listar threads não-lidas com nome do anúncio no topo, (b) ler histórico de mensagens
    da thread distinguindo lado do cliente x lado do vendedor + id estável da mensagem,
    (c) digitar e enviar texto + capturar id da mensagem enviada. Isso vira `PlaywrightMessenger`
    implementando `MessengerIO`.
  - Depois disso falta o entry-point/CLI: um loop que chama `orchestrator.passo()` com delay
    aleatório + limite diário global + modo dry-run (mitigações de risco listadas no plano).
  - Plano completo do projeto em `/home/antonio/.claude/plans/vamos-planejar-esse-projeto-cuddly-spark.md`.
  - Branches encadeadas: `feat/catalog` → `feat/prompt-builder` → `feat/reply-policy` →
    `feat/state-store` → `feat/gemini-client` → `feat/messenger-io` → `feat/orchestrator` →
    `docs/initial-state`. Decidir como integrar em `main` (PR único, sequência de PRs, ou
    rebase).