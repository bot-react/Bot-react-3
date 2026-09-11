import sys
import asyncio
import os
from datetime import datetime, timezone, timedelta

import discord
from discord.ext import commands
from keep_alive import keep_alive

sys.stdout.reconfigure(line_buffering=True)

print("🚀 Dang khoi dong ung dung danh boss...", flush=True)

TOKENS = [
    os.getenv("DISCORD_TOKEN_1"),
    os.getenv("DISCORD_TOKEN_2"),
]

BOSS_CHANNEL_ID = 1340657013683650651

TZ_VN = timezone(timedelta(hours=7))


def is_boss_time():
    now_vn = datetime.now(timezone.utc).astimezone(TZ_VN)
    hour, minute = now_vn.hour, now_vn.minute

    in_slot = (hour == 12 and 0 <= minute <= 15) or (hour == 19 and 0 <= minute <= 15)
    return in_slot, now_vn


def find_boss_button(components):
    if not components:
        return None, "Đánh Boss"
    for row in components:
        for comp in row.children:
            label = comp.label or ""
            lbl_lower = label.lower()
            style = comp.style

            is_red = (style == discord.ButtonStyle.red)
            if (is_red or "đánh boss" in lbl_lower or "danh boss" in lbl_lower) and "bxh" not in lbl_lower:
                return comp, label if label else "Đánh Boss"
    return None, "Đánh Boss"


async def process_boss_button(bot, message):
    valid_time, now_vn = is_boss_time()
    if not valid_time:
        return

    if not message.author.bot or not message.components:
        return

    target_button, target_label = find_boss_button(message.components)
    if not target_button:
        return

    try:
        await target_button.click()
        print(
            f"💥 [{now_vn.strftime('%H:%M:%S')} VN - BOSS - {bot.user}] ĐÃ CLICK NÚT [{target_label}] THÀNH CÔNG!",
            flush=True,
        )
    except Exception as e:
        print(
            f"❌ [{now_vn.strftime('%H:%M:%S')} VN - BOSS - {bot.user}] Lỗi khi click nút: {e}",
            flush=True,
        )


async def start_single_bot(token, index):
    if not token:
        print(f"⚠️ Token ở vị trí [{index + 1}] bị trống!", flush=True)
        return

    token_clean = token.strip().strip('"').strip("'")
    if not token_clean:
        print(f"⚠️ Token ở vị trí [{index + 1}] không hợp lệ!", flush=True)
        return

    print(f"🔄 Đang kết nối Token [{index + 1}]...", flush=True)

    bot = commands.Bot(
        command_prefix=[],
        help_command=None,
        self_bot=True,
        max_messages=100
    )

    @bot.event
    async def on_ready():
        print(f"✅ Self-bot [{bot.user}] (Acc {index + 1}) đã sẵn sàng bắt boss!", flush=True)

    @bot.event
    async def on_message(message):
        if message.channel.id == BOSS_CHANNEL_ID:
            await process_boss_button(bot, message)

    @bot.event
    async def on_message_edit(before, after):
        if after.channel.id == BOSS_CHANNEL_ID:
            await process_boss_button(bot, after)

    try:
        await bot.start(token_clean)
    except Exception as e:
        print(f"❌ Lỗi khởi chạy tài khoản ({token_clean[:10]}...): {e}", flush=True)


async def main():
    print("🌐 Đang khởi động Web Server keep_alive...", flush=True)
    keep_alive()

    active_tokens = [t for t in TOKENS if t and t.strip()]

    if not active_tokens:
        print("❌ Chưa cấu hình biến môi trường DISCORD_TOKEN_1 và DISCORD_TOKEN_2!", flush=True)
        return

    print(f"🔑 Tìm thấy {len(active_tokens)} token hợp lệ. Đang khởi chạy...", flush=True)

    tasks = [start_single_bot(token, i) for i, token in enumerate(active_tokens)]
    await asyncio.gather(*tasks)


if __name__ == "__main__":
    asyncio.run(main())
