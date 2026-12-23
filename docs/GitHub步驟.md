# 用 VS Code 分次提交到 GitHub

先解壓縮，在 VS Code 用 File → Open Folder 開啟看得到 README.md 的專題資料夾。以下步驟適用於新建的專題，電腦需已安裝 Git 並設定好提交用的姓名和電子郵件。若已有老師指定的 Git 儲存庫，請把程式放進原儲存庫並沿用它的遠端設定。

1. 打開 Terminal → New Terminal。新專題先執行 `git init`，再執行 `git status` 確認清單。
2. 每完成一組功能的檢查，就依序執行該組的兩行指令。每次 commit 前可用 `git diff --cached --stat` 檢查即將提交的檔案。不要提交 wifi_config.py 或含密碼的私人副本。
3. 以下為依功能分組的建議，請依實際檢查、修改的內容寫下紀錄。

## 1　確認腳位、燈號、蜂鳴器與網路範本
```sh
git add .gitignore esp32
git commit -m "加入雙感測器車位與防撞判斷及 MQTT 設定範本"
```

## 2　核對訂閱主題與四個輸出
```sh
git add node-red docs/topics.md
git commit -m "加入 Node-RED 儀表板流程與 MQTT 欄位說明"
```

## 3　執行電腦端範例並查看輸出
```sh
uv sync
uv run src/main.py
```
輸入 1，確認最近 4.0 cm、平均 12.0 cm 後再提交。
```sh
git add src pyproject.toml uv.lock docs/sample.jsonl
git commit -m "加入停車紀錄匯入、距離統計及 JSON 存檔"
```

## 4　執行模擬測試並核對門檻
```sh
uv run python -m unittest discover -s tests -v
git add tests docs/checks.md
git commit -m "測試車位與防撞門檻、失敗處理及紀錄匯入"
```

## 5　確認圖表與說明符合實物
```sh
git add README.md docs
git commit -m "補上硬體分解圖、架構圖、接線與重現步驟"
git log --oneline -5
git status
```

## 發布與確認

在 VS Code 左側 Source Control 點 Publish Branch 或 Publish to GitHub。使用學校允許的帳號，若選 Private，必須邀請授課老師並確認老師能讀取。已有遠端設定時用 Push。到 GitHub 開啟儲存庫，確認能看到 README 圖片、程式和提交紀錄，複製儲存庫網址到老師指定的位置。GitHub 網址不能替代平台要求的 ZIP。

.gitignore 只影響 Git。用 Windows 壓縮前，確認沒有把真實 wifi_config.py、.venv、data 或 .git 放進繳交檔。最簡單的做法是另外重新解壓一份乾淨的程式包，再放入簡報和影片。若後來修改了程式，記得也要更新繳交版。
