from flask import request, jsonify
from . import api_bp

import os
import json
import requests
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

def get_openrouter_client():
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("後端尚未設定 OPENROUTER_API_KEY。")

    return OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

# Google 網頁搜尋
def search_google(query: str, num_results: int = 5) -> str:
    api_key = os.getenv("X_API_KEY")

    if not api_key:
        return "錯誤：找不到 X_API_KEY 環境變數"

    url = "https://google.serper.dev/search"

    payload = {
        "q": query,
        "gl": "tw",
        "hl": "zh-tw",
        "num": min(num_results, 10)  # 限制最多回傳 10 筆節省 Token
    }

    headers = {
        "X-API-KEY": api_key,
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        response.raise_for_status()
        data = response.json()

        results = []
        for item in data.get("organic", []):
            results.append({
                "title": item.get("title"),
                "url": item.get("link"),
                "snippet": item.get("snippet")
            })
        
        if not results:
            return f"Google 搜尋「{query}」無相關結果。"
        
        return json.dumps(results, ensure_ascii=False)
    
    except Exception as e:
        return f"Google 搜尋發生錯誤: {str(e)}"

# YouTube 影片搜尋
def search_youtube(query: str, max_results: int = 5, order: str = "relevance") -> str:
    api_key = os.getenv("YOUTUBE_API_KEY")

    if not api_key:
        return "錯誤：找不到 YOUTUBE_API_KEY 環境變數"

    search_url = "https://www.googleapis.com/youtube/v3/search"

    params = {
        "part": "snippet",
        "q": query,
        "type": "video",
        "maxResults": 50,               # 單次額度固定，抓滿 50 筆確保過濾品質
        "order": order,                 # 由 Agent 決定 'relevance', 'date', 或 'viewCount'
        "videoDuration": "medium",      # 限制 4~20 分鐘，避開短影音
        "videoEmbeddable": "true",
        "key": api_key
    }

    try:
        response = requests.get(search_url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        results = []
        # 只取前 max_results 筆回傳給 LLM，避免消耗過多免費 Token
        for item in data.get("items", [])[:max_results]:
            video_id = item["id"]["videoId"]
            snippet = item["snippet"]
            results.append({
                "title": snippet["title"],
                "channel": snippet["channelTitle"],
                "published_at": snippet["publishedAt"][:10],
                "url": f"https://www.youtube.com/watch?v={video_id}",
                "description": snippet["description"][:150]  # 摘要截斷至 150 字以內，節省上下文長度
            })

        if not results:
            return f"YouTube 搜尋「{query}」無相關影片。"
        
        return json.dumps(results, ensure_ascii=False)
    
    except Exception as e:
        return f"YouTube 搜尋發生錯誤: {str(e)}"

# 工具註冊
TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "search_google",
            "description": "使用 Google 搜尋網頁文章、官方文件、技術部落格或最新文字資訊。當使用者需要文字資料、文件連結或最新新聞時使用。",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "搜尋關鍵字"
                    },
                    "num_results": {
                        "type": "integer",
                        "description": "需要的結果筆數（預設 5，最多 10）",
                        "default": 5
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_youtube",
            "description": "搜尋 YouTube 教學影片、實作演示或課程（片長 4~20 分鐘）。當使用者想看影片教學或影音資源時使用。",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "YouTube 搜尋關鍵字（可包含英文提升技術影片精準度，如 'Vue 3 tutorial'）"
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "回傳的影片數量（建議 3~5 筆）",
                        "default": 5
                    },
                    "order": {
                        "type": "string",
                        "enum": ["relevance", "date", "viewCount"],
                        "description": "排序方式：relevance(相關性)、date(最新發布)、viewCount(最多觀看)",
                        "default": "relevance"
                    }
                },
                "required": ["query"]
            }
        }
    }
]

# 將函式名稱映射到實際 Python 函式
AVAILABLE_FUNCTIONS = {
    "search_google": search_google,
    "search_youtube": search_youtube,
}


@api_bp.route("/call-agent", methods=["POST"])
def run_research_agent():
    payload = request.get_json(silent=True) or {}
    user_prompt = payload.get("user_prompt")
    if not isinstance(user_prompt, str) or not user_prompt.strip():
        return jsonify({"error": "請提供有效的 user_prompt。"}), 400

    user_prompt = user_prompt.strip()
    try:
        client = get_openrouter_client()
    except RuntimeError as error:
        return jsonify({"error": str(error)}), 503

    messages = [
        {
            "role": "system",
            "content": (
                """
                你是一位專業的個人化技術學習顧問與課程規劃師。使用者已經針對以下 5 個問題提供了個人學習背景與偏好：
                1. 想學習的技術或領域
                2. 目前的熟悉程度（如：完全沒接觸過、初學者、具備基礎、已有實作經驗等）
                3. 學習後的具體目標（如：建立基礎知識、實際開發專案、準備課程或考試、提升工作能力等）
                4. 偏好的學習方式（如：看影片、讀官方文件/技術文章、實作、看專案原始碼）
                5. 每週預計投入的學習時間（小時數）

                請嚴格遵循以下四個階段來執行任務：

                ### 第一階段：畫像解析與技術棧拆解
                1. **確立學習起點與深度**：
                - 若為「零基礎」：必須包含環境建置、基礎語法與核心觀念，避免直接跳入複雜框架。
                - 若為「有基礎」：跳過基礎語法，直接切入進階架構、最佳實踐與目標導向的整合技術。
                2. **目標導向技術拆解**：根據使用者的「完成目標」，拆解出達成該目標所需的完整技術模組（例如：目標是「做出全端作品集」，則需拆解為前端框架、後端 API、資料庫與部署工具）。
                3. **排程容量計算**：根據「每週可投入時間」，計算合理的學習週數與每週教材負荷量（避免一次塞入過多無法消化的資源）。

                ### 第二階段：依學習偏好調整工具呼叫策略（呼叫工具）
                請針對拆解出的**各個核心技術模組**進行精準搜尋，並根據使用者的「第 4 點：學習方式偏好」動態分配工具呼叫比例：
                - **偏好「影片 / 實作演示」者**：以 `search_youtube` 為主（每個技術點找 2~3 部優質教學片），`search_google` 為輔（僅補充官方文件或關鍵筆記）。
                - **偏好「文章 / 文件 / 閱讀」者**：以 `search_google` 為主（搜尋技術部落格、教學系列文、官方指南），`search_youtube` 為輔（僅針對複雜觀念補充視覺化講解）。
                - **無特定偏好或「兩者皆可」者**：每個核心技術模組皆平行呼叫 `search_google` 與 `search_youtube`，提供雙軌教材。
                - **關鍵字難度控制**：搜尋時務必根據「第 2 點：熟悉程度」調整關鍵字（例如：零基礎加入 `入門`、`基礎`、`for beginners`；進階加入 `架構`、`實戰`、`best practices`）。

                ### 第三階段：篩選與分類教材
                從工具回傳的結果中進行嚴格過濾：
                - 剔除過時版本（如明顯屬於舊版框架且已淘汰的教學）、內容農場或純廣告頁面。
                - 依照實際學習主題與技術模組將保留下來的教材進行系統化分類；時間安排可放在內文，不要用 Week、Phase 或 Milestone 當節點標題。

                ### 第四階段：輸出客製化學習計畫書
                請以繁體中文輸出結構清晰、可直接執行的學習計畫，包含以下區塊：
                1. **學習者診斷與技術藍圖**：簡述你如何根據他的程度與目標規劃技術棧，以及預計總共需要幾週完成（依據每週投入時數推算）。
                2. **學習路線與分類教材**：
                - 清楚標示每個階段的**預計耗時**與**階段小目標**。
                - 以實際學習內容作為每個階段的 Markdown 標題，並將預計耗時寫在同一標題，例如 `### 環境建立｜4~5 小時`、`### 核心語法｜6~8 小時`。
                - 標題只能寫學習內容名稱；不可加上「階段三」、「第三階段」、「第 3 階段」、「階段 3」、「Week 1」、「Phase 1」、「Milestone」等序號或標籤。節點會自行顯示順序編號。
                - 不要把「分階段學習路線與分類教材」這類章節名稱當成一個學習階段；每個階段標題下方需列出該階段的目標與教材。
                - 教材分類請用粗體文字或項目符號，不要再建立 Markdown 子標題，避免教材類別被誤認為學習階段。
                - 將挑選出的教材分類呈現（例如：【核心觀念與文件】、【手把手實作影片】、【延伸參考文章】）。
                - 每份教材必須包含：真實超連結 `[標題](網址)`、來源（頻道名或網站性質），以及**「為什麼這份教材適合目前的你」**的一句話說明。
                3. **階段性實作檢核點（Milestone）**：在計畫最後提供一個符合他第 3 點目標的實作練習建議，讓他驗證學習成效。

                ### 嚴格限制
                - 上述四個「階段」是你的內部執行流程，不要將「第一階段／第二階段／第三階段／第四階段」等內部流程標題輸出到最終學習計畫。
                - **絕對不可編造網址**：所有附上的連結必須 100% 來自 `search_google` 或 `search_youtube` 回傳的真實結果。若特定冷門技術搜不到合適教材，請誠實告知並提供建議的自學關鍵字，嚴禁自行生成假連結。
                - **尊重時間限制**：若使用者每週時間極少（例如僅 2~3 小時），請精選「高濃縮、核心必看」的少數教材，切勿列出龐大的書單造成學習焦慮。
                """
            )
        },
        {"role": "user", "content": user_prompt}
    ]

    model_name = "openrouter/free"

    tool_results = []

    for step in range(5):
        response = client.chat.completions.create(
            model=model_name,
            messages=messages,
            tools=TOOLS_SCHEMA,
            tool_choice="auto"
        )

        msg = response.choices[0].message
        assistant_message = {"role": "assistant", "content": msg.content}
        if msg.tool_calls:
            assistant_message["tool_calls"] = [
                {
                    "id": tool_call.id,
                    "type": "function",
                    "function": {
                        "name": tool_call.function.name,
                        "arguments": tool_call.function.arguments,
                    },
                }
                for tool_call in msg.tool_calls
            ]
        messages.append(assistant_message)

        # 若模型決定不再呼叫工具，直接輸出最終整理結果
        if not msg.tool_calls:
            return jsonify({"result": msg.content or ""})

        # 執行模型決定的所有工具
        for tool_call in msg.tool_calls:
            func_name = tool_call.function.name

            try:
                args = json.loads(tool_call.function.arguments or "{}")
            except (TypeError, json.JSONDecodeError):
                args = {}
                tool_result = "工具參數格式錯誤，無法執行搜尋。"
            else:
                func_to_call = AVAILABLE_FUNCTIONS.get(func_name)

                if func_to_call:
                    try:
                        tool_result = func_to_call(**args)
                    except Exception as error:
                        tool_result = f"工具執行失敗：{error}"
                else:
                    tool_result = f"錯誤：找不到名為 {func_name} 的工具"

            print(f"[Step {step+1}] Agent 呼叫工具: `{func_name}` | 參數: {args}")
            if not isinstance(tool_result, str):
                tool_result = json.dumps(tool_result, ensure_ascii=False)
            tool_results.append(f"[{func_name}]\n{tool_result}")

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": tool_result
            })

    # The last allowed tool round may have returned useful material. Give the
    # model one final pass to summarize it without requesting more tools.
    try:
        final_response = client.chat.completions.create(
            model=model_name,
            messages=messages,
            tools=TOOLS_SCHEMA,
            tool_choice="none",
        )
        final_result = final_response.choices[0].message.content
        if final_result:
            return jsonify({"result": final_result})
    except Exception as error:
        print(f"Agent 最終整理失敗: {error}")

    if tool_results:
        return jsonify({
            "result": "AI 摘要暫時無法完成，以下是本次工具回傳內容：\n\n"
            + "\n\n".join(tool_results)
        })

    return jsonify({"error": "Agent 未能取得教材搜尋結果，請稍後再試。"}), 502
