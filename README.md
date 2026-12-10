# AUTONOMOUS AI CORP

A zero-budget learning prototype for an AI-assisted digital business planner.

## Current capabilities

- CEO-style company status report
- Rule-based task prioritization
- Optional OpenAI-compatible chat model connector
- Local web dashboard and task completion tracking
- Research, product, marketing, and budget-planning modules

## Run locally

Requires Python 3.10 or newer. No third-party packages are required.

Run the text report:

```bash
python main.py
```

Run the local web dashboard:

```bash
python dashboard.py
```

Then open http://127.0.0.1:8000 in a browser on the same device.
The dashboard binds only to the local device, not to the public internet.
Task status is stored in `data/company_state.json`.

## Optional AI model

The app can call a chat-completions-compatible provider when configured. Set these
environment variables in your local environment:

- `AI_BASE_URL`
- `AI_MODEL`
- `AI_API_KEY` (only if your chosen provider requires one)

Do not commit real API keys, passwords, or tokens. The example file is
`.env.example`; it is documentation only and is not loaded automatically.

A provider may charge for usage. Do not add billing details or purchase credits
without an adult's help and explicit approval. The project remains usable without
connecting a model.

## Safety boundaries

This prototype creates plans and tracks local task status. It does not register
businesses, open accounts, send messages, publish content, sign contracts, make
purchases, or move money. Those actions require informed human review and approval.
No income or profit is guaranteed.

## Hosting note

This repository is source code, not a running 24/7 service. Free hosting and
notebook services may sleep, impose quotas, or stop workloads. Continuous hosting
cannot be promised at zero cost.


## Android telefondan web paneli

Mobil tarayıcıda çalışan statik panel `docs/index.html` dosyasındadır. GitHub Pages ile yayınlamak için:

1. Depoda **Settings** bölümünü aç.
2. **Pages** sayfasına gir.
3. **Build and deployment** altında **Deploy from a branch** seç.
4. Branch olarak `main`, klasör olarak `/docs` seçip **Save** düğmesine bas.
5. Yayınlama tamamlandığında GitHub Pages sayfasında verilen adresi Android Chrome'da aç.

Bu panel tarayıcıdaki yerel depolamayı kullanır; görev durumları yalnızca o cihaz/tarayıcıda saklanır. Şu an gerçek bir bulut veritabanı veya otomatik çalışan AI ajanı değildir. Yayınlama ayarını repo sahibi yapmalıdır.
