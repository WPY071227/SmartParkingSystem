from machine import Pin, PWM, time_pulse_us
import time
import wifi_config

# 車位測距儀
trig1 = Pin(16, Pin.OUT)
echo1 = Pin(17, Pin.IN)

# 防撞測距儀
trig2 = Pin(22, Pin.OUT)
echo2 = Pin(23, Pin.IN)

# RGB LED
red = Pin(18, Pin.OUT)
green = Pin(19, Pin.OUT)
blue = Pin(21, Pin.OUT)

# 蜂鳴器
buzzer = PWM(Pin(4))
buzzer.freq(700)
buzzer.duty(1023)  # 與停止發聲時相同

# 測量距離
def distance(trig, echo):
    """測量物體距離，單位為公分"""
    trig.value(0)
    time.sleep_us(2)
    trig.value(1)
    time.sleep_us(10)
    trig.value(0)

    try:
        t = time_pulse_us(echo, 1, 30000)
    except OSError:
        return None

    if t < 0:
        return None

    return t / 58

# 控制燈光
def led(r, g, b):
    """控制RGB三色燈"""
    red.value(r)
    green.value(g)
    blue.value(b)

# 控制蜂鳴器
def beep(second):
    """控制蜂鳴器發聲間隔"""
    buzzer.duty(512)
    time.sleep(0.1)
    buzzer.duty(1023)
    time.sleep(second)

# 主程式
def main():
    """輪流測距、控制燈光與警示，再送出當次資料。"""

    # 記錄上一次距離
    last = None

    while True:

        d1 = distance(trig1, echo1)
        time.sleep(0.07)
        d2 = distance(trig2, echo2)

        # 車位判斷
        if d1 is None:
            led(0, 0, 0)
            status = "測距失敗"
            available = "-"

        elif last is not None and abs(d1 - last) > 2:
            led(0, 0, 1)
            status = "車輛移動中"

            if d1 < 15:
                available = 0
            else:
                available = 1

        elif d1 < 15:
            led(1, 0, 0)
            status = "已停車"
            available = 0

        else:
            led(0, 1, 0)
            status = "尚有空位"
            available = 1

        last = d1

        # 防撞判斷
        if d2 is None:
            buzzer.duty(1023)
            warning = "無有效資料"

        elif d2 > 10:
            buzzer.duty(1023)
            warning = "安全"

        elif d2 > 8:
            beep(0.6)
            warning = "注意距離"

        elif d2 > 6:
            beep(0.3)
            warning = "注意距離"

        elif d2 > 5:
            beep(0.1)
            warning = "注意距離"

        else:
            buzzer.duty(512)
            warning = "危險"

        # 距離取小數點後一位
        if d2 is not None:
            d2 = round(d2, 1)

        # 整理傳送給 Node-RED 的資料
        data = {
            "status": status,
            "available": available,
            "warning": warning,
            "distance": d2
        }

        # Wi-Fi 連線及 MQTT 傳送
        wifi_config.update(d1, data)

        time.sleep(0.07)

# 執行主程式
if __name__ == "__main__":
    try:
        main()
    finally:
        led(0, 0, 0)
        buzzer.duty(1023)
        wifi_config.close()
