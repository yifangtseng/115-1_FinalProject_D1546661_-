# PetCare｜寵物飲水與環境提醒
ESP32 量測飲水容器的水位與室內環境，以 RGB 燈提醒照護者，並將紀錄送到 Dashboard 和電腦。

## 情境與使用者故事
身為寵物照護者，我希望離開水盆時也能看到剩餘水量，回家後能查出何時缺水，因為只在經過時看一眼容易錯過補水時機。水位低於 30% 時亮紅燈。CO₂ 達 1000 ppm、溫度達 30 °C 或濕度達 75% 也會觸發提醒。這些是專題示範門檻。

## 硬體與接線
|元件與數量|元件腳位 → ESP32|供電與安裝|
|---|---|---|
|ESP32-WROOM-32 開發板 ×1|USB 接電腦；所有模組共地|USB 5 V，GPIO 3.3 V|
|SCD41 模組 ×1|SDA → 21、SCL → 22|3.3 V、GND|
|HC-SR04 ×1|Trig → 5、Echo 經分壓 → 18|5 V、GND；標準 5 V Echo 須降至 3.3 V，例如 Echo 至 GPIO 串 1 kΩ、GPIO 至地接 2 kΩ|
|TDS 模組與探棒 ×1|類比輸出 → 34|依原圖使用支援 3.3 V 的模組；輸出不得超過 GPIO 電壓|
|共陰 RGB LED ×1|R → 25、G → 26、B → 27，共陰 → GND|每色串 220 Ω，共 3 顆|
|麵包板 ×1、杜邦線一組、USB 線 ×1、水杯 ×1|依圖連接|將超音波固定於杯口上方，探棒放入水中；固定件型式待實機確認|

![圖 1 系統與網路架構](docs/architecture.png)

![圖 2 原始手繪裝置與腳位](docs/exploded_view.png)

圖 2 為原始接線草圖。HC-SR04 Echo 的分壓以接線表為準。

## MQTT 規劃
|Topic|方向|Payload 範例|QoS／Retain|
|---|---|---|---|
|D1546661/aita/esp32|板端 → Broker → Python、Node-RED|{"water":25,"status":"warning", …}|0／否|
|D1546661/aita/esp32/control|指令發布者 → Broker → 板端|{"water":40}|0／否|

[完整 JSON、單位與傳輸選擇](docs/topics.md)。每約 10 秒更新一次，離線期間沒有補傳。看到上次讀值時，應比對圖表時間。

## 安裝與執行
1. 在專案根目錄執行 `uv sync --locked`。若 Broker 需要登入，在本機環境設定 `MQTT_USER` 和 `MQTT_PASS`。
2. 將 `esp32/wifi_config.example.py` 複製為 `esp32/wifi_config.py`，在副本填入連線資料。將副本及同目錄 main.py、scd.py、sensors.py 上傳至具備 umqtt.simple 的 MicroPython 板端根目錄，重開機。
3. 在電腦執行 `uv run src/main.py`。選 1 並輸入正整數秒數（例如 60）接收資料；選 2 查閱 data/petcare.csv，選 3 顯示平均、最大與最小值。沒有板子也能操作選單。
4. 啟動 Node-RED，在 Manage palette 安裝 node-red-dashboard，Import 匯入 node-red/flow.json。在 MQTT 節點的 Broker 設定填入帳密後 Deploy，開啟 http://localhost:1880/ui 。手機連同一個區域網路時，以電腦區網 IP 取代 localhost。
5. 將感測器到水面的距離從 2 cm 增至 6 cm，觀察水位從 100% 降至 0%，核對板端 LED、Dashboard 與 CSV 時間。

## 已知限制與未來工作
水位依杯型校正，TDS 僅供觀察趨勢。Wi-Fi 或 Broker 失聯時板端重試；SCD41 啟動失敗亮藍燈重試，執行中讀取例外發布 error。未來可加入離線指示與本地暫存。實機結果、班級與影片需由作者補入。
## 參考資料與 AI 使用
設計依據為課程期末專題規格、原始手繪圖與本專案程式。參考 [MicroPython ESP32](https://docs.micropython.org/en/latest/esp32/quickref.html)、[Paho Python](https://eclipse.dev/paho/files/paho.mqtt.python/html/)、[Node-RED Dashboard](https://flows.nodered.org/node/node-red-dashboard)。Codex 協助整理接線與文件、修改設定及例外處理並執行離線檢查。作者請依自己的實作填寫親自修改與驗證的項目。
