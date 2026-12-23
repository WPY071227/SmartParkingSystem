"""智慧停車系統的電腦端工具。可使用範例，或貼入 Thonny 的實機紀錄。"""
from pathlib import Path
from records import parse_line, save_records, summarize

ROOT = Path(__file__).resolve().parents[1]


def read_lines(mode):
    """選擇資料來源，回傳多行文字。"""
    if mode == "1":
        with open(ROOT / "docs" / "sample.jsonl", encoding="utf-8") as file:
            return file.readlines()

    print("貼上 Thonny 的「已執行發布」整行或 JSON，可連貼多行。空白行結束。")
    lines = []
    while True:
        line = input().strip()
        if not line:
            return lines
        lines.append(line)


def main():
    """檢查選單輸入，統計這一批紀錄，再將範例和實機資料分開保存。"""
    mode = input("1 範例測試 / 2 貼上實機紀錄 / 0 離開，請選擇：").strip()
    while mode not in ("0", "1", "2"):
        mode = input("請輸入 0、1 或 2：").strip()
    if mode == "0":
        return

    records = []
    lines = read_lines(mode)
    for line in lines:
        row = parse_line(line)
        if row is not None:
            records.append(row)
    print(f"讀取 {len(records)} 筆，略過 {len(lines) - len(records)} 行。")
    if not records:
        print("沒有可儲存的資料，請檢查四個欄位。")
        return

    count, nearest, average = summarize(records)
    if count:
        print(f"有效距離 {count} 筆，最近 {nearest:.1f} cm，平均 {average:.1f} cm。")
    else:
        print("這一批沒有有效的牆面距離。")
    folder = "sample" if mode == "1" else "device"
    path = save_records(records, ROOT / "data" / folder)
    print(f"已儲存到 {path}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, UnicodeError) as error:
        print("讀寫失敗，請檢查檔案位置、編碼或權限。", error)
    except (KeyboardInterrupt, EOFError):
        print("已停止。")
