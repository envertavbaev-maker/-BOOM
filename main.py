from keep_alive import keep_alive

# запустим веб-сервер в фоне
keep_alive()

import os
import requests
from telegram import Bot
import time
import asyncio

# 🔧 Настройки
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHANNEL_ID = os.getenv("TELEGRAM_CHANNEL_ID", "@boom_crypto_boom")
PUMP_THRESHOLD = float(os.getenv("PUMP_THRESHOLD", "15"))  # % роста за сутки для сигнала
CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", "300"))  # секунд между проверками (5 минут)

if not TOKEN:
    print("❌ Ошибка: TELEGRAM_BOT_TOKEN не установлен!")
    print("Пожалуйста, установите переменную окружения TELEGRAM_BOT_TOKEN")
    exit(1)

bot = Bot(token=TOKEN)

def get_top_movers():
    """Получает топ-20 криптовалют с наибольшим ростом за 24 часа"""
    url = "https://api.binance.com/api/v3/ticker/24hr"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        movers = sorted(data, key=lambda x: float(x["priceChangePercent"]), reverse=True)
        return movers[:20]  # топ-20 растущих монет
    except requests.RequestException as e:
        print(f"⚠️ Ошибка при получении данных Binance: {e}")
        return []

async def send_signal(symbol, change, price, volume):
    """Отправляет сигнал о росте криптовалюты в Telegram канал"""
    try:
        # Форматируем объём торгов
        volume_formatted = f"{float(volume):,.0f}"
        price_formatted = f"{float(price):,.8f}".rstrip('0').rstrip('.')
        
        message = (
            f"🚀 *{symbol}* +{change}% за 24ч\n"
            f"💲 Цена: {price_formatted}\n"
            f"📈 Объём торгов: ${volume_formatted}\n"
            f"https://www.tradingview.com/symbols/{symbol}/"
        )
        await bot.send_message(chat_id=CHANNEL_ID, text=message, parse_mode="Markdown")
        print(f"✅ Сигнал отправлен: {symbol} (+{change}%)")
    except Exception as e:
        print(f"⚠️ Ошибка при отправке сигнала для {symbol}: {e}")

async def main():
    """Основной цикл мониторинга криптовалют"""
    print("🤖 Бот запущен ✅")
    print(f"📊 Порог сигнала: +{PUMP_THRESHOLD}% за 24ч")
    print(f"⏱️ Интервал проверки: {CHECK_INTERVAL} сек")
    print(f"📢 Канал: {CHANNEL_ID}")
    print("-" * 50)
    
    sent_signals = set()  # Отслеживание отправленных сигналов
    
    while True:
        try:
            top = get_top_movers()
            
            if not top:
                print("⚠️ Не удалось получить данные, повторная попытка...")
                await asyncio.sleep(30)
                continue
            
            current_pumps = set()
            for coin in top:
                price_change = float(coin["priceChangePercent"])
                symbol = coin["symbol"]
                
                if price_change > PUMP_THRESHOLD:
                    current_pumps.add(symbol)
                    
                    # Отправляем сигнал только если еще не отправляли
                    if symbol not in sent_signals:
                        await send_signal(
                            symbol,
                            coin["priceChangePercent"],
                            coin["lastPrice"],
                            coin["quoteVolume"]
                        )
                        sent_signals.add(symbol)
            
            # Очищаем старые сигналы (монеты, которые больше не в топе)
            sent_signals = sent_signals.intersection(current_pumps)
            
            print(f"⏳ Следующая проверка через {CHECK_INTERVAL} сек...")
            await asyncio.sleep(CHECK_INTERVAL)
            
        except KeyboardInterrupt:
            print("\n👋 Бот остановлен пользователем")
            break
        except Exception as e:
            print(f"❌ Неожиданная ошибка: {e}")
            await asyncio.sleep(30)

if __name__ == "__main__":
    asyncio.run(main())
