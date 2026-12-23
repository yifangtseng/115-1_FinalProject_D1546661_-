import json
import time
import os
from datetime import datetime
import paho.mqtt.client as mqtt

from storage import save_data, read_data
from analysis import get_values, statistics


BROKER = "mqtt.clearsky.idv.tw"
PORT = 1883
TOPIC = "D1546661/aita/esp32"

USER = os.getenv("MQTT_USER")
PASSWORD = os.getenv("MQTT_PASS")

def on_message(client, userdata, msg):
    """接收 MQTT 資料並儲存。"""

    try:
        data = json.loads(msg.payload.decode())

        record = {
            "time": datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        }

        keys = [
            "temp", "hum", "co2", "distance",
            "water", "tds", "status"
        ]

        for key in keys:
            record[key] = data.get(key)

        if save_data(record):
            print("已儲存：", record)

    except (ValueError, TypeError, AttributeError) as e:
        print("資料錯誤：", e)


def on_connect(client, userdata, flags, reason_code, properties):
    """連線成功後，訂閱板子的感測資料。"""
    if reason_code == 0:
        client.subscribe(TOPIC)
        print("已訂閱：", TOPIC)
    else:
        print("連線失敗：", reason_code)


def receive_data(seconds):
    """在指定時間內接收 MQTT 資料。"""

    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id="D1546661_pc",
        protocol=mqtt.MQTTv311
    )

    if USER:
        client.username_pw_set(USER, PASSWORD)
    client.on_message = on_message

    client.on_connect = on_connect

    try:
        client.connect(BROKER, PORT, 60)

        print("開始接收資料...")

        end = time.monotonic() + seconds

        while time.monotonic() < end:
            result = client.loop(timeout=1)

            if result != mqtt.MQTT_ERR_SUCCESS:
                print("錯誤代碼：", result)
                print("錯誤原因：", mqtt.error_string(result))
                return False

        return True

    except (OSError, ValueError) as e:
        print("MQTT 錯誤：", e)
        return False

    finally:
        client.disconnect()


def show_statistics(records):
    """顯示各感測器的統計結果。"""

    sensors = {
        "temp": "溫度",
        "hum": "濕度",
        "co2": "二氧化碳",
        "water": "水位",
        "tds": "TDS"
    }

    for key in sensors:

        values = get_values(records, key)
        result = statistics(values)

        if result is not None:
            print(f"\n{sensors[key]}")
            print(f"平均值：{result['avg']:.2f}")
            print(f"最大值：{result['max']:.2f}")
            print(f"最小值：{result['min']:.2f}")

        else:
            print(f"{sensors[key]}：無資料")


def main():
    """顯示選單，依照輸入接收或查詢資料。"""

    while True:

        print("\n===== PetCare =====")
        print("1. 接收並儲存 MQTT 資料")
        print("2. 查看歷史資料")
        print("3. 查看統計結果")
        print("0. 離開")

        choice = input("請輸入選項：")

        if choice == "1":

            try:
                seconds = int(input("接收秒數："))

                if seconds <= 0:
                    print("秒數必須大於 0")
                    continue

                receive_data(seconds)

            except ValueError:
                print("請輸入整數")

        elif choice == "2":

            records = read_data()

            for row in records:
                print(row)

            print(f"共 {len(records)} 筆資料")

        elif choice == "3":

            records = read_data()
            show_statistics(records)

        elif choice == "0":
            break

        else:
            print("輸入錯誤，請重新輸入")


if __name__ == "__main__":
    main()