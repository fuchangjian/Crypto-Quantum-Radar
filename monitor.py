import os
import time
import requests

# 读取 GitHub Secrets 里的 Telegram 配置
TG_BOT_TOKEN = os.environ.get("TG_BOT_TOKEN")
TG_CHAT_ID = os.environ.get("TG_CHAT_ID")

# 要监控的币种
SYMBOLS = ["BTCUSDT", "ETHUSDT"]

# 价格波动超过这个百分比就报警（0.02 = 2%）
THRESHOLD = 0.02

API_URL = "https://api.binance.com/api/v3/ticker/24hr"


def send_message(text):
    """发送 Telegram 通知"""
    url = f"https://api.telegram.org/bot{TG_BOT_TOKEN}/sendMessage"
    data = {"chat_id": TG_CHAT_ID, "text": text}
    try:
        requests.post(url, data=data, timeout=10)
        print(f"已发送通知: {text}")
    except Exception as e:
        print(f"通知发送失败: {e}")


def get_prices():
    """从 Binance 获取当前价格"""
    try:
        resp = requests.get(API_URL, timeout=10)
        data = resp.json()
        prices = {}
        for item in data:
            if item["symbol"] in SYMBOLS:
                prices[item["symbol"]] = float(item["lastPrice"])
        return prices
    except Exception as e:
        print(f"获取价格失败: {e}")
        return {}


def main():
    print("监控启动...")
    last_prices = get_prices()

    while True:
        time.sleep(300)  # 每 5 分钟检查一次
        current_prices = get_prices()

        if not current_prices:
            continue

        for symbol in SYMBOLS:
            if symbol not in last_prices or symbol not in current_prices:
                continue

            old = last_prices[symbol]
            new = current_prices[symbol]
            change = (new - old) / old

            if abs(change) >= THRESHOLD:
                direction = "上涨" if change > 0 else "下跌"
                msg = (
                    f"🚨 {symbol} {direction} {abs(change)*100:.2f}%\n"
                    f"价格: {old:.2f} → {new:.2f}"
                )
                send_message(msg)

        last_prices = current_prices


if __name__ == "__main__":
    main()
