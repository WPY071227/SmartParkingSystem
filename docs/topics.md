# MQTT 通訊紀錄

ESP32 將一筆讀數整理成字典，透過 json.dumps 轉成字串，再編碼為位元組傳送。Node-RED 的 MQTT In 已設定輸出 JSON 物件，Function 節點直接取出四個欄位。

| 角色 | Topic | QoS | Retain | Payload 範例 |
|---|---|---|---|---|
| ESP32 發布 | `parking_demo/7f4a92c8/status` | 1 | false | `{"status":"已停車","available":0,"warning":"危險","distance":4.0}` |
| Node-RED 訂閱 | `parking_demo/7f4a92c8/#` | 1 | 依發布端 | 接收同一筆資料 |

兩端都連到 test.mosquitto.org 的 TCP 1883。# 代表該層及其下的主題，因此包含 status。QoS 1 有確認機制，偶爾可能重複收到同一筆。關閉 retain 可以避免訂閱時把上次停車狀態當成新消息。

| 輸出 | 欄位 | 意義 | 失敗時 |
|---|---|---|---|
| 1 | status | 車位狀態，由 d1 決定 | 測距失敗 |
| 2 | available | 空位 1、占用 0 | "-" |
| 3 | warning | 安全、注意距離、危險，由 d2 決定 | 無有效資料 |
| 4 | distance | d2 牆面距離，單位 cm，四捨五入至一位小數 | null |

d1 只用於本機判斷。update(d1, data) 沿用原本的參數，發布內容只有 data。d2 先用原始值判斷警示才取小數，因此在門檻附近顯示數字可能相同但警示不同。

如果 Shell 能印出「已執行發布」但儀表板不動，先查看 MQTT In 是否已連線，再比對 Broker、Topic 與 Debug 收到的四個欄位，最後確認已 Deploy。若 Wi-Fi 或 MQTT 已進入離線模式，先恢復網路再重啟 ESP32。
