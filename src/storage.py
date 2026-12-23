import csv
import os

FILE = "data/petcare.csv"

FIELDS = [
    "time", "temp", "hum", "co2",
    "distance", "water", "tds", "status"
]


def save_data(data):
    """將感測資料寫入 CSV。"""

    try:
        os.makedirs("data", exist_ok=True)

        exists = os.path.exists(FILE)

        with open(FILE, "a", newline="",
                  encoding="utf-8") as f:

            writer = csv.DictWriter(
                f, fieldnames=FIELDS
            )

            if not exists or os.path.getsize(FILE) == 0:
                writer.writeheader()

            writer.writerow(data)

        return True

    except (OSError, ValueError) as e:
        print("儲存失敗：", e)
        return False


def read_data():
    """讀取 CSV 中的歷史資料。"""

    records = []

    try:
        with open(FILE, "r",
                  encoding="utf-8") as f:

            reader = csv.DictReader(f)

            for row in reader:
                records.append(row)

    except FileNotFoundError:
        print("尚無歷史資料，請先選 1 接收 MQTT 資料。")
    except (OSError, csv.Error) as e:
        print("讀取失敗：", e)

    return records
