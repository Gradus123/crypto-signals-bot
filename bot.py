import ccxt
import pandas as pd
import asyncio
from aiogram import Bot, Dispatcher

# ==== Настройки ====
TELEGRAM_TOKEN = "8242552470:AAG4Zj-GVf79-Ei9Rlq4RAMyXi66JvsdSVQ"
CHAT_ID = "7932918208"  # ID пользователя или группы
MA_LENGTH = 140
TIMEFRAME = "1h"  # "5m", "15m", "1h", "1d"

symbols = [
    "ACH/USDT", "SPK/USDT", "UNI/USDT", "LTC/USDT", "ETH/USDT",
    "SOL/USDT", "ADA/USDT", "DOGE/USDT", "XRP/USDT", "DOT/USDT",
    "BNB/USDT", "OM/USDT", "ZKJ/USDT", "SKL/USDT", "BID/USDT",
    "VVV/USDT", "BIO/USDT", "PYTH/USDT", "TA/USDT", "LINEA/USDT",
    "M/USDT"
]

# ==== Инициализация ====
exchange = ccxt.binance({"enableRateLimit": True})
bot = Bot(token=TELEGRAM_TOKEN)
dp = Dispatcher(bot)

# ==== Проверка сигналов ====
async def check_signals():
    signals = []

    for sym in symbols:
        try:
            ohlcv = exchange.fetch_ohlcv(sym, timeframe=TIMEFRAME, limit=MA_LENGTH+2)
            df = pd.DataFrame(ohlcv, columns=["time","open","high","low","close","volume"])
            df["ma"] = df["close"].rolling(MA_LENGTH).mean()

            prev_close, last_close = df["close"].iloc[-2], df["close"].iloc[-1]
            prev_ma, last_ma = df["ma"].iloc[-2], df["ma"].iloc[-1]

            if prev_close < prev_ma and last_close > last_ma:
                signals.append(f"✅ LONG: {sym}")
            elif prev_close > prev_ma and last_close < last_ma:
                signals.append(f"❌ SHORT: {sym}")
        except Exception as e:
            print(f"Ошибка для {sym}: {e}")

    if signals:
        msg = "\n".join(signals)
        await bot.send_message(CHAT_ID, f"📢 Сигналы:\n{msg}")

# ==== Цикл обновлений ====
async def main():
    while True:
        await check_signals()
        await asyncio.sleep(60*5)  # проверка каждые 5 минут

if __name__ == "__main__":
    asyncio.run(main())
