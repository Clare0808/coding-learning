# coding-learning

## Project setup
```
npm install
```

### Compiles and hot-reloads for development
```
npm run serve
```

### Compiles and minifies for production
```
npm run build
```

### Lints and fixes files
```
npm run lint
```

### Customize configuration
See [Configuration Reference](https://cli.vuejs.org/config/).

## Google 登入與 MongoDB

1. 複製 `.env.example` 為 `.env`，填入 Google OAuth Web client ID 與 MongoDB URI。
2. 在 Google Cloud OAuth 用戶端設定本機與正式環境的 Authorized JavaScript origins。
3. 預設 MongoDB collection 為 `users`、`courses`、`learning_records`、`learning_plans` 與 `achievements`。課程與記錄以 `google_sub` 欄位關聯 Google 使用者。
4. 安裝後端套件 `pip install -r requirements.txt`，再執行 `npm run start`。

Google Client ID 從後端 `/api/config` 提供給登入按鈕；Google ID token 會由後端驗證，資料 API 只回傳目前登入使用者的 MongoDB 文件。若現有資料庫使用不同的 collection 或關聯欄位，請調整 `.env` 中的 MongoDB 設定。
