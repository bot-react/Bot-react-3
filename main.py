import asyncio
import os
import random
import discord
from discord.ext import commands
from keep_alive import keep_alive

# ==================== CẤU HÌNH BAN ĐẦU ====================
prefix = "!"
TOKEN = os.getenv("DISCORD_TOKEN")

# Trong discord.py-self dành cho user account, không sử dụng intents
bot = commands.Bot(
    command_prefix=prefix,
    help_command=None,
    case_insensitive=True,
    self_bot=True,
)

TARGET_CHANNEL_ID = 1381302690335952988


# ==================== HÀM FARM EXP TỰ ĐỘNG ====================
async def auto_farm_exp():
    await bot.wait_until_ready()
    channel = bot.get_channel(TARGET_CHANNEL_ID)

    if not channel:
        print(
            f"❌ Không tìm thấy kênh với ID {TARGET_CHANNEL_ID}. Vui lòng kiểm tra lại ID hoặc quyền hạn!"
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

    # Tạo task chạy ngầm tự động cày EXP ngay khi online
    bot.loop.create_task(auto_farm_exp())


# ==================== KÍCH HOẠT DỊCH VỤ ====================
# Khởi chạy Flask Server ngầm (giữ ping/port nếu cần)
keep_alive()

# Đăng nhập Self-bot bằng Token từ biến môi trường
try:
    if TOKEN:
        bot.run(TOKEN, bot=False, reconnect=True)
    else:
        print("❌ Chưa cấu hình biến môi trường DISCORD_TOKEN trên Railway!")
except Exception as e:
    print(f"❌ Lỗi kết nối không thể khởi động Self-bot: {e}", flush=True)
