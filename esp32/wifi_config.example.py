import network, time, machine, ubinascii, json
from umqtt.simple import MQTTClient

# ==============================
# MQTT 設定
# ==============================

# MQTT 伺服器位置
broker_addr = "test.mosquitto.org"

# MQTT 連接埠
broker_port = 1883

# 使用 ESP32 的唯一識別碼作為用戶端 ID
client_id = ubinascii.hexlify(machine.unique_id())

# MQTT 發布主題
topic = b"parking_demo/7f4a92c8/status"


# ==============================
# Wi-Fi 設定
# ==============================

ssid = ""       # Wi-Fi 名稱
password = ""   # Wi-Fi 密碼

# 建立 Wi-Fi 連線物件
station = network.WLAN(network.STA_IF)

# 重新啟動 Wi-Fi
station.active(False)
time.sleep(1)
station.active(True)


# ==============================
# 搜尋並連接 Wi-Fi
# ==============================

def find_ssid(target_ssid, target_pw):

    """搜尋指定的基地台，回傳是否連線成功。"""
    if not target_ssid:
        print("尚未填入 Wi-Fi 名稱")
        return False

    try:
        networks = station.scan()
    except OSError as error:
        print("掃描失敗", error)
        return False

    # 逐一檢查附近的 Wi-Fi
    for net in networks:

        # 判斷是否找到指定的 Wi-Fi
        if net[0] == target_ssid.encode():

            # 連接 Wi-Fi
            try:
                station.connect(target_ssid, target_pw)
            except OSError as error:
                print("Wi-Fi 連線錯誤", error)
                return False

            # 最多等待 30 秒
            for i in range(30):

                # 判斷是否連線成功
                if station.isconnected():
                    print("WiFi連接成功")
                    return True

                time.sleep(1)

            break

    # 找不到 Wi-Fi 或連線失敗
    return False


# ==============================
# 遞迴函式：計算重新連線等待時間
# ==============================

def retry_delay(n):
    """使用遞迴計算 MQTT 重試等待秒數"""
    if n <= 1:
        return 2
    return 2 * retry_delay(n - 1)


# ==============================
# 連接 MQTT
# ==============================

# 尚未建立 MQTT 連線
mqtt_client = None

# 判斷 Wi-Fi 是否連線成功
if find_ssid(ssid, password):

    print("Wi-Fi 已連線")

    # 第一次連線加上最多三次重試
    for i in range(4):

        try:
            # 建立 MQTT 用戶端
            mqtt_client = MQTTClient(
                client_id,
                broker_addr,
                port=broker_port,
                keepalive=60
            )

            # 連接 MQTT 伺服器
            mqtt_client.connect()

            print("MQTT連接成功")

            # 連線成功後離開迴圈
            break

        except Exception as error:

            # 發生錯誤時顯示錯誤訊息
            print("MQTT連接失敗", error)

            mqtt_client = None

            # 如果還有重試機會
            if i < 3:

                # 呼叫遞迴函式計算等待時間
                wait_time = retry_delay(i + 1)

                print("等待", wait_time, "秒後重新連線")

                # 等待指定秒數
                time.sleep(wait_time)

            else:

                # 三次重試都失敗
                print("MQTT連線失敗，進入離線模式")

else:

    # Wi-Fi 連線失敗仍可執行硬體功能
    print("WiFi連接失敗，進入離線模式")


# ==============================
# 傳送停車資料
# ==============================

def update(d1, data):
    """將停車資料轉換成 JSON 並透過 MQTT 發布"""

    global mqtt_client

    # 確認 MQTT 已建立連線
    if mqtt_client is not None:

        try:

            # 將字典轉換成 JSON 字串
            output_str = json.dumps(data)

            # 將資料發布到指定的 Topic
            mqtt_client.publish(
                topic,
                output_str.encode(),
                retain=False,
                qos=1
            )

            # 顯示已發布的資料
            print("已執行發布：", topic, output_str)

        except Exception as error:

            # MQTT 傳送失敗時顯示錯誤
            print("MQTT傳送失敗", error)

            # 停止傳送 MQTT 資料
            # 讓硬體功能繼續運作
            mqtt_client = None


# ==============================
# 關閉 MQTT
# ==============================

def close():
    """關閉 MQTT 連線"""

    if mqtt_client is not None:
        try:
            mqtt_client.disconnect()
        except OSError as error:
            print("MQTT 已斷線", error)
