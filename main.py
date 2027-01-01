import os
from threading import Thread
import discord
import requests
from flask import Flask

app = Flask("")

@app.route("/")
def home():
    return "OK"

def run():
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))

def keep_alive():
    Thread(target=run, daemon=True).start()

APP_ID = 1588460165538123866
TOKEN = os.environ["DISCORD_TOKEN"]
GIF_URL = "https://imglink.cc/cdn/8aLlg9-O2T.gif"

def get_external_asset(url):
    res = requests.post(
        f"https://discord.com/api/v9/applications/{APP_ID}/external-assets",
        headers={"Authorization": TOKEN},
        json={"urls": [url]}
    )
    print("STATUS:", res.status_code, "BODY:", res.text)
    if res.status_code == 200 and res.json():
        return "mp:" + res.json()[0]["external_asset_path"]
    return None

client = discord.Client()

@client.event
async def on_ready():
    asset = get_external_asset(GIF_URL)
    assets = {"large_image": asset} if asset else {}
    activity = discord.Activity(
        application_id=APP_ID,
        type=discord.ActivityType.playing,
        name="18+",
        details="Sweetie Fox",
        assets=assets
    )
    await client.change_presence(activity=activity)

keep_alive()
client.run(TOKEN)
