# Currency Converter

> Project #26 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

A Flask web app and JSON API that converts between 13 currencies using live
rates from `open.er-api.com`, with a built-in offline rate table so it still
works without internet.

## Features

- Clean web UI with live conversion as you type
- JSON endpoints: `/api/rates` and `/api/convert`
- One-hour in-memory cache to avoid hammering the free API
- Automatic fallback to bundled rates if the network fails
- Input validation with clear error messages
- RWF, KES, UGX, TZS, ZAR and other regional currencies included

## Install and run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate      # macOS / Linux
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000.

## API

```bash
curl "http://127.0.0.1:5000/api/convert?from=USD&to=RWF&amount=100"
```

```json
{
  "amount": 100.0,
  "from": "USD",
  "rate": 1300.0,
  "result": 130000.0,
  "source": "fallback",
  "to": "RWF"
}
```

`source` is `live` or `fallback`, so clients can tell where the rate came from.

## Test

```bash
python -m unittest -v
```

The tests mock the rate provider, so they never touch the network.

## Layout

| File | Purpose |
|------|---------|
| `app.py` | Flask routes and rate provider |
| `templates/index.html` | Converter UI |
| `static/style.css` | Styling |
| `test_app.py` | API tests |

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 2: Real Projects.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/currency-converter)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t currency-converter .
docker run -p 8000:8000 -e PORT=8000 currency-converter
```
