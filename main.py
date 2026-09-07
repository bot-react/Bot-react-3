import asyncio
import os
import random
from datetime import datetime, timezone, timedelta

import discord
from discord.ext import commands
from keep_alive import keep_alive

# ==================== CẤU HÌNH BAN ĐẦU ====================
prefix = "!"
TOKEN = os.getenv("DISCORD_TOKEN")

# Khởi tạo Self-bot (Không dùng intents đối với User Account)
bot = commands.Bot(
    command_prefix=prefix,
    help_command=None,
    case_insensitive=True,
    self_bot=True,
)

TARGET_CHANNEL_ID = 1381302690335952988  # Kênh farm EXP
BOSS_CHANNEL_ID = 1340657013683650651    # Kênh đánh Boss

TZ_VN = timezone(timedelta(hours=7))


# ==================== KIỂM TRA GIỜ VIỆT NAM (12h & 19h) ====================
def is_boss_time():
    now_vn = datetime.now(timezone.utc).astimezone(TZ_VN)
    hour, minute = now_vn.hour, now_vn.minute

    # Kiểm tra khung giờ 12h00 - 12h15 hoặc 19h00 - 19h15
    in_slot = (hour == 12 and 0 <= minute <= 15) or (hour == 19 and 0 <= minute <= 15)
    return in_slot, now_vn


# ==================== MÔ-ĐUN TÌM NÚT ĐỎ ĐÁNH BOSS ====================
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


# ==================== XỬ LÝ CLICK NÚT ĐÁNH BOSS ====================
async def process_boss_button(message):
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
            f"💥 [{now_vn.strftime('%H:%M:%S')} VN - BOSS] ĐÃ CLICK NÚT [{target_label}] THÀNH CÔNG!",
            flush=True,
        )
    except Exception as e:
        print(
            f"❌ [{now_vn.strftime('%H:%M:%S')} VN - BOSS] Lỗi khi click nút: {e}",
            flush=True,
        )


# ==================== HÀM FARM EXP TỰ ĐỘNG ====================
async def auto_farm_exp():
    await bot.wait_until_ready()
    channel = bot.get_channel(TARGET_CHANNEL_ID)

    if not channel:
        print(
            f"❌ Không tìm thấy kênh farm EXP với ID {TARGET_CHANNEL_ID}. Vui lòng kiểm tra lại ID hoặc quyền hạn!",
            flush=True,
        )
        return

    # Lấy danh sách emoji tĩnh từ server chứa kênh chỉ định (nếu có)
    emoji_list = (
        [em for em in channel.guild.emojis if not em.animated]
        if hasattr(channel, "guild") and channel.guild
        else []
    )

    print("===== 🔥 BẮT ĐẦU LUỒNG CÀY EXP TỰ ĐỘNG =====", flush=True)
    print(f"📦 Đã nạp thành công {len(emoji_list)} emoji tĩnh từ máy chủ.", flush=True)

    if not emoji_list:
        print(
            "⚠️ Máy chủ này không có emoji tĩnh nào. Luồng tự động chuyển sang gửi chữ mặc định.",
            flush=True,
        )

    while not bot.is_closed():
        try:
            if emoji_list:
                so_luong = random.randint(1, 1)
                chosen = random.sample(emoji_list, so_luong)
                text = "".join(str(em) for em in chosen)
            else:
                text = f"farm exp {random.randint(100, 999)}"

            await channel.send(text)
            print(f"✨ [FARM EXP] Đã gửi: {text}", flush=True)

        except Exception as e:
            print(f"❌ [FARM EXP] Gặp lỗi khi gửi tin nhắn: {e}", flush=True)

        # Khoảng nghỉ ngẫu nhiên từ 60 đến 90 giây giữa mỗi lần gửi
        await asyncio.sleep(random.randint(60, 90))


# ==================== CÁC HÀM SỰ KIỆN ====================
@bot.event
async def on_ready():
    print(f"✅ Self-bot {bot.user} đã lên sóng thành công!", flush=True)
    print(f"🎯 ID Kênh chỉ định farm EXP: {TARGET_CHANNEL_ID}", flush=True)
    print(f"⚔️ ID Kênh đánh Boss: {BOSS_CHANNEL_ID} (Tự động click khung 12h & 19h)", flush=True)

    # Tạo task chạy ngầm tự động cày EXP ngay khi online
    bot.loop.create_task(auto_farm_exp())


@bot.event
async def on_message(message):
    await bot.process_commands(message)

    if message.channel.id == BOSS_CHANNEL_ID:
        await process_boss_button(message)


@bot.event
async def on_message_edit(before, after):
    if after.channel.id == BOSS_CHANNEL_ID:
        await process_boss_button(after)


# ==================== KÍCH HOẠT DỊCH VỤ ====================
# Khởi chạy Flask Server ngầm
keep_alive()

# Đăng nhập Self-bot
try:
    if TOKEN:
        token_clean = TOKEN.strip().strip('"').strip("'")
        bot.run(token_clean, reconnect=True)
    else:
        print("❌ Chưa cấu hình biến môi trường DISCORD_TOKEN!", flush=True)
except Exception as e:
    print(f"❌ Lỗi kết nối không thể khởi động Self-bot: {e}", flush=True)
