
# PetCare MQTT Topic 規劃表

## 1. MQTT Broker 設定

| 項目 | 設定 |
|---|---|
| Broker | mqtt.clearsky.idv.tw |
| Port | 1883 |
| 通訊協定 | MQTT |
| 資料格式 | JSON |
| 感測資料 Topic | D1546661/aita/esp32 |

## 2. Topic 規劃

| Topic | 發布端 | 訂閱端 | 用途 | QoS | Retain |
|---|---|---|---|---|---|
| D1546661/aita/esp32 | ESP32 | Node-RED、Python | 傳送感測資料 | 0 | False |
| D1546661/aita/esp32/control | MQTT 指令發布者 | ESP32 | 更新低水位門檻，例如 `{"water":40}` | 0 | False |

## 3. 感測資料格式範例

```json
{
    "temp": 22.7,
    "hum": 64.4,
    "co2": 1261,
    "distance": 5.4,
    "water": 74.5,
    "tds": 91.2,
    "status": "warning"
}
```


## 4. 欄位說明

| 欄位 | 說明 | 單位 |
|---|---|---|
| temp | 室內溫度 | °C |
| hum | 相對濕度 | % |
| co2 | 二氧化碳濃度 | ppm |
| distance | 超音波測量距離 | cm |
| water | 剩餘水位百分比 | % |
| tds | TDS 估測值 | ppm |
| status | 系統狀態 | 無 |

## 5. QoS 說明

本專題的感測資料使用 QoS 0，適合持續更新的即時監測資料。此方式傳輸負擔較低，但不保證每一筆訊息都能成功送達。

## 6. Retain 說明

感測資料不使用 Retain，避免新訂閱者將先前的感測資料誤認為即時數據。

## 7. 安全性說明

Wi-Fi 與 MQTT 帳號密碼不公開於 GitHub Repository，執行前須自行設定連線資訊。

控制指令只更新記憶體，重新開機恢復預設值。QoS 0 指令可能遺失，可重新發送相同設定；不保留指令可避免重新連線後套用舊門檻。
