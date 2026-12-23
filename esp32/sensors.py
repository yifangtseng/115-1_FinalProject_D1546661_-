from machine import Pin, ADC, time_pulse_us
import time

# 超音波感測器
trig = Pin(5, Pin.OUT)
echo = Pin(18, Pin.IN)

# TDS 感測器
tds = ADC(Pin(34))
tds.atten(ADC.ATTN_11DB)
tds.width(ADC.WIDTH_12BIT)


def read_distance():
    trig.value(0)
    time.sleep_us(2)

    trig.value(1)
    time.sleep_us(10)
    trig.value(0)

    duration = time_pulse_us(echo, 1, 30000)

    if duration < 0:
        return None

    distance = duration * 0.0343 / 2

    return round(distance, 2)


def read_water_level(distance, full, empty):
    """計算剩餘水位百分比"""
    if distance is None:
        return None

    if empty <= full:
        raise ValueError("水位校正設定錯誤")

    level = (empty - distance) / (empty - full) * 100

    if level > 100:
        level = 100
    elif level < 0:
        level = 0

    return round(level, 1)


def read_tds(temperature):
    values = []

    for i in range(10):
        values.append(tds.read())
        time.sleep_ms(20)

    average = sum(values) / len(values)

    voltage = average / 4095 * 3.3

    compensation = 1 + 0.02 * (temperature - 25)

    v = voltage / compensation

    value = (133.42 * v ** 3
             - 255.86 * v ** 2
             + 857.39 * v) * 0.5

    if value < 0:
        value = 0

    return round(value, 1)
