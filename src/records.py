"""解析 ESP32 發送的四個欄位，統計有效的牆面距離。"""
import json
from datetime import datetime


def parse_line(line):
    """從一行 Thonny 訊息或 JSON 中取出一筆有效資料，格式錯誤時回傳 None。"""
    start = line.find("{")
    if start == -1:
        return None
    try:
        data = json.loads(line[start:])
        status = data["status"]
        available = data["available"]
        warning = data["warning"]
        distance = data["distance"]
    except (ValueError, TypeError, KeyError, RecursionError):
        return None

    if status not in ("尚有空位", "已停車", "車輛移動中", "測距失敗"):
        return None
    if warning not in ("安全", "注意距離", "危險", "無有效資料"):
        return None
    if available != "-" and (type(available) != int or available not in (0, 1)):
        return None
    if distance is not None:
        if type(distance) not in (int, float) or not 0 <= distance <= 520:
            return None

    return {"status": status, "available": available,
            "warning": warning, "distance": distance}


def summarize(records):
    """忽略測距失敗的資料，回傳有效筆數、最近距離與平均距離。"""
    distances = []
    for row in records:
        if row["distance"] is not None:
            distances.append(row["distance"])
    if not distances:
        return 0, None, None
    return len(distances), min(distances), sum(distances) / len(distances)


def save_records(records, folder):
    """每批讀數存成一份 JSON 陣列，以電腦的匯入時間命名。"""
    folder.mkdir(parents=True, exist_ok=True)
    filename = datetime.now().strftime("parking_%Y%m%d_%H%M%S_%f.json")
    path = folder / filename
    with open(path, "x", encoding="utf-8") as file:
        json.dump(records, file, ensure_ascii=False, indent=2)
    return path
