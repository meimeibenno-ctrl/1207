# HakTalk 客語微光 (Hakka Glow)

一款以短時間、低壓力練習為主的客語 Web App。包含生活情境跟讀、通勤快閃題目與匿名打卡牆。前端使用原生 HTML、CSS、JavaScript，後端使用 Python 3.12 與 Flask。

## 專案結構

```text
.
├── app.py
├── data/
│   └── scenarios.json
├── render.yaml
├── requirements.txt
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
└── templates/
    └── index.html
```

`preview.html` 是免安裝的單檔畫面預覽，供快速查看 UI 使用。它的互動資料只存在瀏覽器記憶體；正式執行請使用 Flask。

## 本機執行

請先安裝 Python 3.12，並在專案根目錄開啟終端機。

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

若 PowerShell 尚未允許啟用虛擬環境，也可以直接使用虛擬環境中的 Python 安裝及啟動：

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py
```

### macOS / Linux

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

啟動後開啟 <http://127.0.0.1:5000/>。麥克風錄音通常需要 localhost 或 HTTPS 網址，並由使用者在瀏覽器允許麥克風權限。

## API

| 方法 | 路徑 | 用途 |
| --- | --- | --- |
| `GET` | `/api/scenarios` | 取得腔調、情境對話、遊戲題庫和預設貼文 |
| `POST` | `/api/evaluate` | 回傳模擬發音練習鼓勵回饋 |
| `GET` | `/api/posts` | 取得打卡牆貼文 |
| `POST` | `/api/posts` | 建立匿名心得貼文 |
| `POST` | `/api/posts/<post_id>/like` | 為貼文按讚 |

`POST /api/evaluate` JSON 範例：

```json
{
  "phrase": "阿婆，食飽吂？",
  "dialect": "四縣腔"
}
```

## Render 部署

專案包含 `render.yaml`。在 Render 建立 Blueprint 時，設定會使用 `pip install -r requirements.txt` 安裝依賴，並以以下命令啟動：

```bash
gunicorn app:app
```

若在 Render 建立一般 Web Service，Runtime 選 Python，Build Command 填 `pip install -r requirements.txt`，Start Command 填 `gunicorn app:app`。

目前貼文和按讚資料寫入 `data/scenarios.json`。部署到沒有持久化磁碟的環境時，檔案資料可能在重新部署或服務重啟後遺失；若要長期保存，請改接資料庫或設定持久化儲存。

## 功能備註

- 瀏覽器語音朗讀使用 Web Speech API；可用語音會依瀏覽器與作業系統而不同。
- 錄音使用 MediaRecorder API，錄音檔留在瀏覽器端供重聽，發音評分 API 目前是模擬回饋。
- 社群牆目前沒有帳號系統，發文為匿名示範功能。
