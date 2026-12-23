import network
import time
import json
import scd
import sensors

from machine import Pin
from umqtt.simple import MQTTClient


# ---- MQTT Settings ----
STUDENT_ID = "D1546661"

from wifi_config import WIFI_SSID, WIFI_PASS, MQTT_BROKER, MQTT_PORT, MQTT_USER, MQTT_PASS

CLIENT_ID = STUDENT_ID.encode()

TOPIC = b"D1546661/aita/esp32"
CONTROL_TOPIC = b"D1546661/aita/esp32/control"

INTERVAL = 10


# ---- RGB LED ----
red = Pin(25, Pin.OUT)
green = Pin(26, Pin.OUT)
blue = Pin(27, Pin.OUT)


# ---- 水位設定 ----
FULL_DISTANCE = 2
EMPTY_DISTANCE = 6


# ---- 異常提醒門檻 ----
CO2_LIMIT = 1000
TEMP_LIMIT = 30
HUM_LIMIT = 75
WATER_LIMIT = 30


def wifi_connect():
    """連接 Wi-Fi"""

    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)

    if not wlan.isconnected():
        wlan.connect(WIFI_SSID, WIFI_PASS)

        for i in range(20):
            if wlan.isconnected():
                break

            time.sleep(1)

    if not wlan.isconnected():
        raise RuntimeError("Wi-Fi connect failed")

    print("Wi-Fi IP:", wlan.ifconfig()[0])


def mqtt_connect():
    """連接 MQTT 並訂閱控制主題"""

    c = MQTTClient(
        CLIENT_ID,
        MQTT_BROKER,
        port=MQTT_PORT,
        user=MQTT_USER,
        password=MQTT_PASS,
        keepalive=60
    )

    c.set_callback(mqtt_callback)
    c.connect()
    c.subscribe(CONTROL_TOPIC)

    print("MQTT connected:", MQTT_BROKER)
    print("Subscribed:", CONTROL_TOPIC)

    return c


def mqtt_callback(topic, msg):
    """收到 {"water": 40} 時，更新低水位提醒門檻。"""
    global WATER_LIMIT
    try:
        data = json.loads(msg.decode())
        value = float(data["water"])
        if 0 <= value <= 100:
            WATER_LIMIT = value
            print("水位門檻：", value)
        else:
            print("水位門檻必須介於 0 到 100")
    except (ValueError, KeyError, TypeError) as error:
        print("水位指令錯誤：", error)


def set_led(r, g, b):
    """設定 RGB LED 顏色"""

    red.value(r)
    green.value(g)
    blue.value(b)


def check_status(data):
    """判斷環境及飲水狀態"""

    required = ["co2", "temp", "hum", "water"]

    for key in required:
        if data.get(key) is None:
            return "error"

    if data["co2"] >= CO2_LIMIT:
        return "warning"

    elif data["temp"] >= TEMP_LIMIT:
        return "warning"

    elif data["hum"] >= HUM_LIMIT:
        return "warning"

    elif data["water"] < WATER_LIMIT:
        return "warning"

    else:
        return "normal"


def update_led(status):
    """根據監測狀態控制 LED"""

    if status == "normal":
        set_led(0, 1, 0)

    elif status == "warning":
        set_led(1, 0, 0)

    else:
        set_led(0, 0, 1)


def read_sensors():
    """讀取所有感測器並回傳字典"""

    if not scd.data_ready():
        return None

    co2, temp, hum = scd.read_measurement()

    distance = sensors.read_distance()

    water = sensors.read_water_level(
        distance,
        FULL_DISTANCE,
        EMPTY_DISTANCE
    )

    tds = sensors.read_tds(temp)

    data = {
        "co2": co2,
        "temp": temp,
        "hum": hum,
        "distance": distance,
        "water": water,
        "tds": tds
    }

    return data


def main():
    """執行 PetCare 監測系統"""

    # 1. 初始化 SCD41
    time.sleep(1)

    while True:
        try:
            scd.stop_periodic_measurement()
            scd.start_periodic_measurement()
            break
        except OSError as error:
            update_led("error")
            print("SCD41 初始化失敗，5 秒後重試", error)
            time.sleep(5)

    # 2. 初始化 MQTT
    client = None

    print("PetCare 系統啟動")
    time.sleep(5)

    while True:
        try:
            data = read_sensors()
            if data is not None:
                data["status"] = check_status(data)
                update_led(data["status"])
        except Exception as error:
            print("感測器讀取失敗：", error)
            data = {"status": "error"}
            update_led("error")

        try:
            if client is None:
                wifi_connect()
                client = mqtt_connect()
            client.check_msg()
            if data is not None:
                client.publish(TOPIC, json.dumps(data).encode())
        except Exception as e:
            print("MQTT error:", e)

            if client is not None:
                try:
                    client.disconnect()
                except Exception:
                    pass

            client = None

            print("等待重新連線...")

        time.sleep(INTERVAL)


if __name__ == "__main__":
    main()
