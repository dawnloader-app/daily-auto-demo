"""يسجّل سعر الدولار مقابل الجنيه المصري في data/usd_egp.csv

بيشتغل من غير أي API key: بيستخدم open.er-api.com المجاني.
بيشتغل لوحده عن طريق GitHub Actions (شوف .github/workflows/daily.yml).
"""

import csv
import datetime as dt
import json
import os
import urllib.request

API_URL = "https://open.er-api.com/v6/latest/USD"
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "usd_egp.csv")


def fetch_usd_egp():
    """يرجّع سعر 1 دولار بالجنيه المصري."""
    with urllib.request.urlopen(API_URL, timeout=30) as resp:
        payload = json.load(resp)
    if payload.get("result") != "success":
        raise RuntimeError("API error: %s" % payload.get("result"))
    return round(float(payload["rates"]["EGP"]), 4)


def main():
    rate = fetch_usd_egp()
    today = dt.datetime.now(dt.timezone.utc).date().isoformat()
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)

    rows = []
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, newline="", encoding="utf-8") as f:
            rows = [r for r in csv.reader(f) if r]

    header = rows[0] if rows else ["date", "usd_egp"]
    body = [r for r in rows[1:] if r[0] != today]  # لو النهارده موجود، نستبدله
    body.append([today, "%.4f" % rate])
    body.sort(key=lambda r: r[0])

    with open(DATA_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(body)

    print("%s: 1 USD = %.4f EGP" % (today, rate))


if __name__ == "__main__":
    main()
