# Week 02 — Multi-model AI Chat Backend

Interactive command-line chat with explicit `mock`, `openai`, and `gemini` providers. The default mode is an offline mock and uses no API key. Live providers are optional and make real network requests that may incur provider charges.

## Requirements and exact commands

Python 3.10 or newer; standard library only; no package installation required. From the repository root:

```powershell
cd week-02
python --version
python -m unittest discover -s tests -v
python fixture_demo.py
python chat_cli.py --provider mock
python chat_cli.py --provider openai
python chat_cli.py --provider gemini
```

For the interactive chat, type messages and enter `exit` to quit. The OpenAI and Gemini commands display a clear local configuration error when their respective key is missing; no network request is made in that case. Set `OPENAI_API_KEY` or `GEMINI_API_KEY` in your local shell before choosing a live provider. Never paste a key into source code, `.env.example`, a screenshot, or GitHub.

## Architecture and API key boundary

```text
You (CLI)  ->  Application/backend (chat_cli.py + chat_backend.py)  ->  selected provider API
                      holds provider key in its local process environment
```

In this learning CLI, the application/backend process reads the key from an environment variable and sends it directly to the chosen provider. In a deployed product, keep the key on a trusted application server; do not put it in a browser or client app. `ChatConfig.from_env()` only inspects local configuration. `require_credentials()` runs before either adapter can construct a request. Provider selection rejects unknown names; it never silently falls back.

## What is implemented

- Normalized `ChatResult` for live and mock responses; empty provider text becomes a clear user-facing response.
- OpenAI Chat Completions and Gemini `generateContent` adapters using Python's standard-library HTTP client.
- Fixture cases for valid text, empty text, and a provider exception; `fixture_demo.py` prints the UI response for each.
- `samples/fixture_demo_output.txt` preserves the observed fixture demonstration output.
- Independent conversation histories, empty-input handling, and clean `exit`/EOF/Ctrl+C behavior.
- An async stream simulator with three chunks, combined output, and an interruption case.
- `evaluation.csv` records results from the included offline regression tests. Fixtures and held-out messages are separate from CLI demo text.

## Execution mode and limits

Automated evaluation and the default CLI use deterministic mocks, with no network access. Selecting OpenAI or Gemini with a key sends your message and conversation history to that third party. Live provider calls were not part of the offline regression tests. Provider response formats, model availability, account access, pricing, quotas, and network errors can change. Streaming is simulated only; the live adapters currently use non-streaming calls. Conversation history exists in memory only and is not persisted.

## Sources

- [OpenAI Chat Completions API](https://platform.openai.com/docs/api-reference/chat)
- [Gemini API text generation](https://ai.google.dev/gemini-api/docs/text-generation)
