from machine import I2C, Pin
import time

SCD41_ADDR = 0x62
i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=100000)


def crc8(data):
    crc = 0xFF

    for b in data:
        crc ^= b

        for i in range(8):
            if crc & 0x80:
                crc = ((crc << 1) ^ 0x31) & 0xFF
            else:
                crc = (crc << 1) & 0xFF

    return crc


def send_cmd(cmd, delay_ms=1):
    high = cmd >> 8
    low = cmd & 0xFF

    i2c.writeto(SCD41_ADDR, bytes((high, low)))
    time.sleep_ms(delay_ms)


def read_words(n):
    buf = i2c.readfrom(SCD41_ADDR, n * 3)
    words = []

    for i in range(n):
        chunk = buf[i * 3:i * 3 + 2]

        if crc8(chunk) != buf[i * 3 + 2]:
            raise OSError("SCD41 CRC error")

        value = (chunk[0] << 8) | chunk[1]
        words.append(value)

    return words


def start_periodic_measurement():
    send_cmd(0x21B1)


def stop_periodic_measurement():
    send_cmd(0x3F86, 500)


def data_ready():
    send_cmd(0xE4B8)

    words = read_words(1)
    status = words[0] & 0x07FF

    if status != 0:
        return True
    else:
        return False

# 回傳二氧化碳、溫度及濕度
def read_measurement():
    send_cmd(0xEC05)

    words = read_words(3)

    co2 = words[0]
    t_raw = words[1]
    rh_raw = words[2]

    temp = -45 + 175 * t_raw / 65535
    hum = 100 * rh_raw / 65535

    return co2, round(temp, 1), round(hum, 1)

