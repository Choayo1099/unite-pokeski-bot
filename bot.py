import base64
import json
import os
import random
import urllib.error
import urllib.request

# 送信先: https://pokeski.fd-sns.com/
MISSKEY_API_URL = base64.b64decode(
    "aHR0cHM6Ly9wb2tlc2tpLmZkLXNucy5jb20vYXBpL25vdGVzL2NyZWF0ZQ=="
).decode("utf-8")

MISSKEY_TOKEN = os.environ["MISSKEY_TOKEN"]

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
      headers={
          "Content-Type": "application/json",
          "Accept": "application/json",
          "User-Agent": (
              "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
              " (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
          ),
      },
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
  with open("pokemons.json", "r", encoding="utf-8") as f:
    pokemons = json.load(f)

  target = random.choice(pokemons)

  # 1投目：ポケモン紹介（パブリック）
  main_text = (
      f"【今日のユナイトポケモン紹介】\n\n"
      f"✨ **{target['name']}**（{target['role']}）\n"
      f"{target['description']}\n\n"
      f"#ポケモンユナイト #ユナイト"
  )
  res = post_note(main_text)
  created_note_id = res["createdNote"]["id"]

  # 2投目：返信欄におすすめ構成を投稿（パブリック）
  reply_text = (
      f"▼ {target['name']}のおすすめ構成\n\n"
      f"🏅 **サポートメダル**\n{target['emblems']}\n\n"
      f"🎒 **もちもの**\n{target['held_items']}\n\n"
      f"⚡ **バトルアイテム**\n{target['battle_item']}"
  )
  post_note(reply_text, reply_id=created_note_id)

if __name__ == "__main__":
  main()
