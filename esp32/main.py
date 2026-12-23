import network
import time
import json
import scd
import sensors

from machine import Pin
from umqtt.simple import MQTTClient


# ---- MQTT Settings ----
STUDENT_ID = "D1546661"

WIFI_SSID = "meiziii"
WIFI_PASS = "JULHaha123rd"

MQTT_BROKER = "mqtt.clearsky.idv.tw"
MQTT_PORT = 1883
MQTT_USER = b"aita"
MQTT_PASS = b"AITAb109"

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
    """接收 MQTT 訊息並修改警告門檻"""

    global CO2_LIMIT
    global TEMP_LIMIT
    global HUM_LIMIT
    global WATER_LIMIT

    print("Received:", msg)

    try:
        data = json.loads(msg.decode())

        if "co2" in data:
            value = int(data["co2"])

            if 400 <= value <= 5000:
                CO2_LIMIT = value

        if "temp" in data:
            value = float(data["temp"])

            if 0 <= value <= 50:
                TEMP_LIMIT = value

        if "hum" in data:
            value = float(data["hum"])

            if 0 <= value <= 100:
                HUM_LIMIT = value

        if "water" in data:
            value = float(data["water"])

            if 0 <= value <= 100:
                WATER_LIMIT = value

        print("門檻更新完成")
        print("CO2:", CO2_LIMIT)
        print("Temp:", TEMP_LIMIT)
        print("Hum:", HUM_LIMIT)
        print("Water:", WATER_LIMIT)

    except Exception as e:
        print("控制訊息錯誤:", e)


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

    scd.stop_periodic_measurement()
    scd.start_periodic_measurement()

    # 2. 初始化 MQTT
    client = None

    print("PetCare 系統啟動")
    time.sleep(5)

    last_publish = time.ticks_ms()

    while True:

        # 3. 讀取感測器
        try:
            data = read_sensors()

            if data is not None:

                status = check_status(data)

                data["status"] = status

                update_led(status)

                print("Sensor:", data)

        except Exception as e:
            print("Sensor error:", e)
            update_led("error")
            data = None

        # 4. MQTT 連線及接收訊息
        try:
            if client is None:
                wifi_connect()
                client = mqtt_connect()

            client.check_msg()

            # 5. 發布感測資料
            if data is not None:

                elapsed = time.ticks_diff(
                    time.ticks_ms(),
                    last_publish
                )

                if elapsed >= INTERVAL * 1000:

                    payload = json.dumps(data)

                    client.publish(
                        TOPIC,
                        payload.encode(),
                        retain=False,
                        qos=0
                    )

                    print("Published:", payload)

                    last_publish = time.ticks_ms()

        except Exception as e:
            print("MQTT error:", e)

            if client is not None:
                try:
                    client.disconnect()
                except Exception:
                    pass

            client = None

            print("等待重新連線...")
            time.sleep(5)

        time.sleep(1)


if __name__ == "__main__":
    main()
