# ZeraCode 個人化程式學習平台

ZeraCode 會依照學習者的主題、熟悉程度、學習目標、教材偏好與每週可投入時間，整理出階段式程式學習計畫，並提供相關文章與影片教材。登入後可保存計畫、查看學習地圖及追蹤教材完成成就。

## Demo 網址

https://coding-learning.onrender.com

<img src="./src/assets/screenshot.png" width="600" />

## 功能介紹

- 使用 Google 帳號登入與登出
- 依學習背景與偏好產生個人化學習計畫
- 搜尋並整理網頁文章與 YouTube 教學影片
- 管理多份學習計畫，並以學習地圖檢視學習階段
- 開啟計畫中的教材並記錄完成成就
- 首頁顯示學習計畫、教材成就與學習記錄摘要
- 使用 MongoDB 保存使用者、課程、學習記錄、計畫及成就資料
- 提供新手導覽與行動裝置版介面

## 使用技術

### 前端

- Vue 3
- Vue Router
- Vuex
- Vue Flow
- Sass

### 後端

- Python 3.12
- Flask
- MongoDB 與 PyMongo
- Google OAuth ID token 驗證
- OpenRouter AI
- Serper 網頁搜尋
- YouTube Data API

### 部署

- Docker
- Render

## 專案啟動方式

### 環境需求

- Node.js 20 或更新版本與 npm
- Python 3.12
- MongoDB 資料庫
- Google OAuth Web client ID
- OpenRouter API Key
- Serper.dev API Key
- YouTube API Key

### 1. 安裝前端套件

在專案根目錄執行：

```bash
npm install
```

### 2. 設定後端環境變數

在 `backend` 目錄建立 `.env`，填入服務所需的設定：

```env
OPENROUTER_API_KEY=你的_OpenRouter_API_Key
X_API_KEY=你的_Serper_API_Key
YOUTUBE_API_KEY=你的_YouTube_Data_API_Key
GOOGLE_CLIENT_ID=你的_Google_OAuth_Web_Client_ID
MONGODB_URI=你的_MongoDB_連線_URI
MONGODB_DATABASE=learning_shiguang
```

### 3. 安裝後端套件

在專案根目錄執行：

```bash
python -m pip install -r requirements.txt
```

### 4. 同時啟動前後端

若要同時啟動前端與後端，請在專案根目錄執行：

```bash
npm run start
```

此指令會透過 `concurrently` 同時執行 `npm run backend` 與 `npm run serve`

### 5. 啟動前後端 (選擇性)

開啟兩個終端機，並在專案根目錄執行下列指令。

終端機一：啟動 Flask API（預設為 `http://localhost:5000`）：

```bash
python backend/app.py
```

終端機二：啟動 Vue 開發伺服器（通常為 `http://localhost:8080`）：

```bash
npm run serve
```

