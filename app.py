"""
龍鑫空白圖框助手 - LINE Bot
用法：傳 300*200*100 自動回傳 RSC 展開圖 PDF
"""

import os
import re
import uuid
import tempfile
from flask import Flask, request, abort, send_file
from linebot.v3 import WebhookHandler
from linebot.v3.exceptions import InvalidSignatureError
from linebot.v3.messaging import (
    Configuration, ApiClient, MessagingApi,
    ReplyMessageRequest, TextMessage
)
from linebot.v3.webhooks import MessageEvent, TextMessageContent

from rsc_core import generate_pdf

app = Flask(__name__)

# 環境變數讀取
CHANNEL_SECRET       = os.environ["LINE_CHANNEL_SECRET"]
CHANNEL_ACCESS_TOKEN = os.environ["LINE_CHANNEL_ACCESS_TOKEN"]
BASE_URL             = os.environ["BASE_URL"]  # 例如 https://xxx.railway.app

configuration = Configuration(access_token=CHANNEL_ACCESS_TOKEN)
handler       = WebhookHandler(CHANNEL_SECRET)

# 暫存 PDF 路徑（key: uuid, value: 檔案路徑）
_pdf_store = {}


def parse_message(text):
    """
    解析使用者訊息，回傳 (L, W, H, top_flap, bot_flap) 或 None
    支援格式：
      300*200*100
      300*200*100 蓋子115
    """
    text = text.strip()
    # 主尺寸
    m = re.match(r'^(\d+(?:\.\d+)?)\*(\d+(?:\.\d+)?)\*(\d+(?:\.\d+)?)', text)
    if not m:
        return None

    L, W, H = float(m.group(1)), float(m.group(2)), float(m.group(3))

    # 蓋片：預設 3層建議值 W/2+2
    flap = round(W / 2 + 2, 1)

    # 有沒有自訂蓋子
    flap_m = re.search(r'蓋子\s*(\d+(?:\.\d+)?)', text)
    if flap_m:
        flap = float(flap_m.group(1))

    return L, W, H, flap, flap


@app.route("/webhook", methods=["POST"])
def webhook():
    signature = request.headers.get("X-Line-Signature", "")
    body = request.get_data(as_text=True)
    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        abort(400)
    return "OK"


@handler.add(MessageEvent, message=TextMessageContent)
def handle_message(event):
    text = event.message.text
    result = parse_message(text)

    with ApiClient(configuration) as api_client:
        line_bot_api = MessagingApi(api_client)

        if result is None:
            # 群組來源靜音，私聊才回使用說明
            source_type = event.source.type
            if source_type in ("group", "room"):
                return
            reply = TextMessage(text=(
                "請用以下格式傳送尺寸：\n"
                "長*寬*高\n\n"
                "範例：\n"
                "300*200*100\n"
                "300*200*100 蓋子115"
            ))
            line_bot_api.reply_message(
                ReplyMessageRequest(
                    reply_token=event.reply_token,
                    messages=[reply]
                )
            )
            return

        L, W, H, top_flap, bot_flap = result
        glue = 35  # 接邊固定 35mm

        # 產生 PDF
        uid = str(uuid.uuid4())
        tmp_path = os.path.join(tempfile.gettempdir(), f"{uid}.pdf")
        generate_pdf(L, W, H, glue, top_flap, bot_flap, tmp_path)

        # 儲存暫存路徑
        _pdf_store[uid] = tmp_path

        # 回傳下載連結
        pdf_url = f"{BASE_URL}/pdf/{uid}"
        reply = TextMessage(text=(
            f"✅ RSC 展開圖產生完成！\n"
            f"L={int(L)} × W={int(W)} × H={int(H)} mm\n"
            f"蓋片：{top_flap} mm\n\n"
            f"📄 下載 PDF：\n{pdf_url}\n\n"
            f"💡 可自定義蓋子大小，格式：\n300*200*100 蓋子115"
        ))
        line_bot_api.reply_message(
            ReplyMessageRequest(
                reply_token=event.reply_token,
                messages=[reply]
            )
        )


@app.route("/pdf/<uid>")
def serve_pdf(uid):
    path = _pdf_store.get(uid)
    if not path or not os.path.exists(path):
        abort(404)
    return send_file(path, mimetype="application/pdf",
                     download_name=f"RSC_{uid[:8]}.pdf")


@app.route("/")
def index():
    return "龍鑫空白圖框助手 LINE Bot 運行中 ✅"


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
