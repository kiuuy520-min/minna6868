
import requests
import os
import time

# 股票代號
stocks = ["7967", "2344", "009827"]

# Telegram 設定
token = os.getenv("TELEGRAM_BOT_TOKEN")
chat_id = os.getenv("TELEGRAM_CHAT_ID")

if not token or not chat_id:
    raise ValueError(
        "缺少 TELEGRAM_BOT_TOKEN 或 TELEGRAM_CHAT_ID，請檢查 GitHub Secrets"
    )

headers = {
    "User-Agent": "Mozilla/5.0"
}

def get_stock_price(stock_id):
    """透過 Yahoo Finance API 查詢台股價格"""

    # 先查詢上市股票，再嘗試上櫃股票
    for suffix in [".TW", ".TWO"]:
        symbol = stock_id + suffix

        url = (
            f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
            "?range=1d&interval=1m"
        )

        response = requests.get(
            url,
            headers=headers,
            timeout=20
        )

        response.raise_for_status()

        data = response.json()
        result = data.get("chart", {}).get("result")

        if result:
            meta = result[0].get("meta", {})
            price = meta.get("regularMarketPrice")

            if price is not None:
                return price, symbol

    return None, None


def send_telegram(message):
    """發送 Telegram 通知"""

    url = f"https://api.telegram.org/bot{token}/sendMessage"

    response = requests.post(
        url,
        json={
            "chat_id": chat_id,
            "text": message
        },
        timeout=20
    )

    response.raise_for_status()

    result = response.json()

    if not result.get("ok"):
        raise RuntimeError(f"Telegram 發送失敗：{result}")


# 開始查詢股票
success_count = 0

for stock_id in stocks:

    try:
        print(f"正在查詢股票：{stock_id}")

        price, symbol = get_stock_price(stock_id)

        if price is None:
            print(f"找不到股票：{stock_id}")
            continue

        message = (
            f"股票價格通知\n"
            f"股票代號：{stock_id}\n"
            f"查詢代碼：{symbol}\n"
            f"目前報價：{price}"
        )

        print(message)

        send_telegram(message)

        success_count += 1

        print(f"股票 {stock_id} 通知成功")

        time.sleep(3)

    except Exception as e:
        print(f"股票 {stock_id} 發生錯誤：{e}")

print("所有股票查詢完成！")
print(f"成功查詢並通知：{success_count} 檔")

if success_count == 0:
    raise RuntimeError("所有股票均查詢失敗，請檢查股票代號或報價 API")
