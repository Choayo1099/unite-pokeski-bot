import base64
import json
import os
import urllib.error
import urllib.request

# システムのURL自動書き換えを回避するため、実行時にURLを復元します
MISSKEY_API_URL = base64.b64decode(
    "aHR0cHM6Ly9wb2tlc2tpLmZkLXNucy5jb20vYXBpL25vdGVzL2NyZWF0ZQ=="
).decode("utf-8")
GROQ_API_URL = base64.b64decode(
    "aHR0cHM6Ly9hcGkuZ3JvcS5jb20vb3BlbmFpL3YxL2NoYXQvY29tcGxldGlvbnM="
).decode("utf-8")

MISSKEY_TOKEN = os.environ["MISSKEY_TOKEN"]
GROQ_API_KEY = os.environ["GROQ_API_KEY"]
MODEL_ID = "llama-3.3-70b-versatile"


def generate_pokemon_info():
  prompt = """
あなたは『ポケモンユナイト』の熟練プレイヤーです。
現在ポケモンユナイトに参戦している全ポケモンの中から【ランダムに1匹】を選び、以下のJSON形式のみで出力してください。余計な解説やMarkdownの装飾は絶対に入れないでください。

{
  "name": "ポケモン名",
  "role": "バトルスタイル（アタック型・バランス型・ディフェンス型・スピード型・サポート型のいずれか）",
  "description": "特徴や立ち回りの魅力的な紹介文（100文字程度・絵文字あり）",
  "emblems": "おすすめのサポートメダル構成（例：グリーン6・ブラック7など）",
  "held_items": "おすすめのもちもの3つ（スラッシュ区切り）",
  "battle_item": "おすすめのバトルアイテム1つ"
}
"""
  payload = {
      "model": MODEL_ID,
      "messages": [{"role": "user", "content": prompt}],
      "max_tokens": 500,
      "temperature": 0.9,
      "response_format": {"type": "json_object"},
  }

  req = urllib.request.Request(
      GROQ_API_URL,
      data=json.dumps(payload).encode("utf-8"),
      headers={
          "Content-Type": "application/json",
          "Authorization": f"Bearer {GROQ_API_KEY}",
          "User-Agent": "Mozilla/5.0",
      },
      method="POST",
  )

  try:
    with urllib.request.urlopen(req) as res:
      result = json.loads(res.read().decode("utf-8"))
      content = result["choices"][0]["message"]["content"]
      return json.loads(content)
  except urllib.error.HTTPError as e:
    error_body = e.read().decode("utf-8")
    print(f"Groq API Error ({e.code}): {error_body}")
    raise


def post_note(text, reply_id=None):
  payload = {
      "i": MISSKEY_TOKEN,
      "text": text,
      "visibility": "public",  # 必ずパブリックで投稿
  }
  if reply_id:
    payload["replyId"] = reply_id

  req = urllib.request.Request(
      MISSKEY_API_URL,
      data=json.dumps(payload).encode("utf-8"),
      headers={"Content-Type": "application/json"},
      method="POST",
  )
  try:
    with urllib.request.urlopen(req) as res:
      return json.loads(res.read().decode("utf-8"))
  except urllib.error.HTTPError as e:
    error_body = e.read().decode("utf-8")
    print(f"Misskey API Error ({e.code}): {error_body}")
    raise


def main():
  # 1. GroqのAIにランダムな1匹とおすすめ構成を生成させる
  target = generate_pokemon_info()

  # 2. 1投目：ポケモン紹介（パブリック）
  main_text = (
      f"【今日のユナイトポケモン紹介】\n\n"
      f"✨ **{target['name']}**（{target['role']}）\n"
      f"{target['description']}\n\n"
      f"#ポケモンユナイト #ユナイト"
  )
  res = post_note(main_text)
  created_note_id = res["createdNote"]["id"]

  # 3. 2投目：返信欄におすすめ構成を投稿（パブリック）
  reply_text = (
      f"▼ {target['name']}のおすすめ構成\n\n"
      f"🏅 **サポートメダル**\n{target['emblems']}\n\n"
      f"🎒 **もちもの**\n{target['held_items']}\n\n"
      f"⚡ **バトルアイテム**\n{target['battle_item']}"
  )
  post_note(reply_text, reply_id=created_note_id)


if __name__ == "__main__":
  main()
