#!/usr/bin/env python3
"""Currency converter web app and JSON API.

Project #26 - Manzi's 100 GitHub Projects Roadmap
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

RATES_URL = "https://open.er-api.com/v6/latest/{base}"
CACHE_SECONDS = 3600

# Units per 1 USD. Used when the live API cannot be reached.
FALLBACK_RATES: dict[str, float] = {
    "USD": 1.0,
    "RWF": 1300.0,
    "EUR": 0.92,
    "GBP": 0.79,
    "KES": 129.0,
    "UGX": 3700.0,
    "TZS": 2500.0,
    "ZAR": 18.5,
    "CAD": 1.36,
    "AUD": 1.52,
    "INR": 83.2,
    "CNY": 7.2,
    "AED": 3.67,
}

_cache: dict[str, tuple[float, dict[str, float], str]] = {}


def get_rates(base: str = "USD") -> tuple[dict[str, float] | None, str]:
    """Return (rates, source) for ``base``. Falls back to bundled rates."""
    base = base.upper()
    now = time.time()

    cached = _cache.get(base)
    if cached and now - cached[0] < CACHE_SECONDS:
        return cached[1], cached[2]

    try:
        with urllib.request.urlopen(RATES_URL.format(base=base), timeout=4) as response:
            payload = json.load(response)
        if payload.get("result") == "success" and isinstance(payload.get("rates"), dict):
            rates = {code: float(value) for code, value in payload["rates"].items()}
            _cache[base] = (now, rates, "live")
            return rates, "live"
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError, OSError):
        pass

    if base not in FALLBACK_RATES:
        return None, "unavailable"

    per_base = FALLBACK_RATES[base]
    rates = {code: value / per_base for code, value in FALLBACK_RATES.items()}
    _cache[base] = (now, rates, "fallback")
    return rates, "fallback"


@app.get("/")
def index():
    return render_template("index.html", currencies=sorted(FALLBACK_RATES))


@app.get("/api/rates")
def rates():
    base = request.args.get("base", "USD").upper()
    data, source = get_rates(base)
    if data is None:
        return jsonify(error=f"Unsupported base currency: {base}"), 400
    return jsonify(base=base, source=source, rates=data)


@app.get("/api/convert")
def convert():
    try:
        amount = float(request.args.get("amount", "1"))
    except ValueError:
        return jsonify(error="amount must be a number"), 400

    if amount < 0:
        return jsonify(error="amount cannot be negative"), 400

    source_currency = request.args.get("from", "USD").upper()
    target = request.args.get("to", "RWF").upper()

    table, source = get_rates(source_currency)
    if table is None:
        return jsonify(error=f"Unsupported currency: {source_currency}"), 400
    if target not in table:
        return jsonify(error=f"Unsupported currency: {target}"), 400

    return jsonify(
        **{
            "from": source_currency,
            "to": target,
            "amount": amount,
            "rate": table[target],
            "result": round(amount * table[target], 4),
            "source": source,
        }
    )


if __name__ == "__main__":
    app.run(debug=True)