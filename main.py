import time
import yfinance as yf
from ta.momentum import RSIIndicator
import requests

TOKEN = "7929811572:AAG3vVQ1noljwCu-pDiotlsJnyQDqsVp16E"
CHAT_ID = "7325961725"

def sende_telegram(nachricht):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    requests.post(url, data={
        "chat_id": CHAT_ID,
        "text": nachricht
    })

def analyse():
    gold = yf.Ticker("GC=F")
    daten = gold.history(period="60d", interval="4h")

    preis = daten["Close"].iloc[-1]
    ema50 = daten["Close"].ewm(span=50).mean().iloc[-1]
    ema200 = daten["Close"].ewm(span=200).mean().iloc[-1]

    rsi = RSIIndicator(close=daten["Close"], window=14)
    rsi_wert = rsi.rsi().iloc[-1]

    buy_score = 0
    sell_score = 0
    gruende = []

    if ema50 > ema200:
        buy_score += 33
        gruende.append("EMA50 liegt über EMA200 → Aufwärtstrend")
    else:
        sell_score += 33
        gruende.append("EMA50 liegt unter EMA200 → Abwärtstrend")

    if preis > ema50:
        buy_score += 33
        gruende.append("Preis liegt über EMA50 → Stärke")
    else:
        sell_score += 33
        gruende.append("Preis liegt unter EMA50 → Schwäche")

    if rsi_wert > 50:
        buy_score += 34
        gruende.append("RSI liegt über 50 → positives Momentum")
    else:
        sell_score += 34
        gruende.append("RSI liegt unter 50 → negatives Momentum")

    trend = "AUFWÄRTS 📈" if ema50 > ema200 else "ABWÄRTS 📉"

    if buy_score >= 70:
        signal = "🟢 KAUFEN"
        vertrauen = buy_score
    elif sell_score >= 70:
        signal = "🔴 VERKAUFEN"
        vertrauen = sell_score
    else:
        signal = "🟡 ABWARTEN"
        vertrauen = max(buy_score, sell_score)

    gruende_text = "\n".join([f"- {grund}" for grund in gruende])

    nachricht = f"""
🥇 XAUUSD / GOLD ANALYSE

Aktueller Goldpreis: {preis:.2f}
EMA 50: {ema50:.2f}
EMA 200: {ema200:.2f}
RSI: {rsi_wert:.2f}

Trend: {trend}
Signal: {signal}
Vertrauen: {vertrauen}%

Gründe:
{gruende_text}
"""

    print(nachricht)
    sende_telegram(nachricht)

print("🚀 XAUUSD Bot läuft jetzt dauerhaft.")
print("⏱️ Prüfung alle 15 Minuten.")

while True:
    try:
        analyse()
    except Exception as fehler:
        sende_telegram(f"⚠️ Fehler im XAUUSD Bot:\n{fehler}")
        print(fehler)

    time.sleep(900)