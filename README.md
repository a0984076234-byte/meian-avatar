# Meian Avatar

**A configurable 3D avatar system with source-grounded dialogue, speech synthesis, and browser-side facial animation.**

[简体中文](README.zh-CN.md) · [Architecture and evaluation](docs/architecture.md) · [Credits and asset terms](ASSETS.md) · [Demo recording](https://github.com/a0984076234-byte/meian-avatar/releases/tag/v0.1.0)

![Meian Avatar showing the 3D character, dialogue, and expanded references](docs/studio.png)

Change a character's persona, reference corpus, GLB, voice, and morph bindings through its character pack. The repository ships with Xie Yuanding, the original Meian project character, and Echo, a fictional researcher with a generated 3D model.

## Run Locally

Use Python 3.10+ and Node.js 22.12+. Run these commands from the repository root in two terminals.

```sh
# Terminal 1
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell equivalent: .\.venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements.txt
python backend/manage.py runserver 127.0.0.1:8765
```

```sh
# Terminal 2
cd frontend
npm ci
npm run dev -- --port 5187
```

Open `http://127.0.0.1:5187/`. Without keys, the API serves prepared answers alongside the corresponding reference cards. The speech button uses the browser's speech synthesis when a suitable voice is available. Select Echo to verify that the model, persona, and reference set all change.

For live dialogue or MiniMax speech, create `backend/.env` from `backend/.env.example`, supply your own settings, and restart Django. `LLM_BASE_URL` is the OpenAI-compatible API base ending before `/chat/completions`. `MINIMAX_BASE_URL` is the full text-to-audio endpoint. Configure these services for trusted users and add authentication and usage limits before exposing paid endpoints.

## Add a Character

1. Create `backend/characters/<id>/` using `echo/` as a working example.
2. Edit `character.json`, `persona.md`, and `sources.json`. Place the model under `frontend/public/assets/models/` and use its relative web path. The morph names must match the GLB targets. Optionally set `voice_id` for a MiniMax voice for this character.
3. Restart Django. The character selector lists the new pack automatically.

## Design

```mermaid
flowchart LR
  UI["Vue studio"] --> API["Django API"]
  API --> PACK["Character pack<br/>Persona · sources · GLB mapping"]
  API --> SEARCH["Lexical retrieval<br/>Recent context · ranked excerpts"]
  SEARCH --> LLM["LLM adapter or prepared answer"]
  LLM --> UI
  API --> TTS["MiniMax or browser speech"]
  TTS --> UI
  UI --> GLB["Three.js renderer<br/>Mouth motion · blink"]
```

The server ranks references with keyword matching and CJK bigrams. The dialogue API returns the answer and the references supplied to generation. A source card shows the retrieved evidence, which a reader can compare with the answer. Speech playback triggers approximate mouth movement in the browser and blinking runs independently.

## Verify

```sh
python backend/manage.py test meian
cd frontend
npm run build
npm exec --package=playwright -- playwright install chromium
npm install --no-save --package-lock=false playwright
node scripts/smoke.mjs
```

The browser smoke test expects both local services. Add `--record` to capture the interaction. The test exercises two characters, source cards, follow-ups, mobile layout, and voice failure handling.

## Project Credits

Yu Qingchen led the project and worked on system design, dialogue backend, persona configuration, speech integration, and evaluation. The Xie Yuanding character and the original Meian experience were developed with the Xunji Meian practice team at Southeast University. The original project case is available at `/project`.

Source code is MIT licensed. Character and demo assets have their own distribution terms in [ASSETS.md](ASSETS.md).
