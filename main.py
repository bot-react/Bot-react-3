import asyncio
import os
import discord
from discord.ext import commands

TOKEN = os.getenv("DISCORD_TOKEN")

TARGET_CHANNEL_ID = 1542547896052875314
TU_TIEN_BOT_ID = 1541798994051727442  # ID con bot Tu Tiên

# --- CẤU HÌNH THỜI GIAN ---
COOLDOWN_PTL = 16        # Cooldown giữa các lần gõ .ptl (16s)
WAIT_11M = 11 * 60       # 11 phút cho .pcc (660s)
WAIT_19M = 19 * 60       # 19 phút cho .pbq -> .pxq (1140s)
PTL_REPEAT_COUNT = 50    # Gõ .ptl 50 lần

bot = commands.Bot(command_prefix="!", self_bot=True)

# -------------------------------------------------------------
# HÀM BẮT BẤT KỲ THÔNG BÁO ĐỘT PHÁ NÀO TỪ BOT TU TIÊN
# -------------------------------------------------------------
def is_breakthrough_msg(message):
    if message.author.id != TU_TIEN_BOT_ID or message.channel.id != TARGET_CHANNEL_ID:
        return False
        
    # Check text thường
    if "Đã đủ điều kiện đột phá!" in message.content:
        return True

    # Check khung Embed (Title, Description, Fields)
    if message.embeds:
        for embed in message.embeds:
            full_text = f"{embed.title or ''} {embed.description or ''}"
            for field in embed.fields:
                full_text += f" {field.name} {field.value}"
            
            if "Đã đủ điều kiện đột phá!" in full_text:
                return True
    return False

# Lắng nghe khi Bot Tu Tiên gửi tin nhắn mới
@bot.event
async def on_message(message):
    if is_breakthrough_msg(message):
        print("🎉 Phát hiện ĐÃ ĐỦ ĐIỀU KIỆN ĐỘT PHÁ! Đang chờ 5s để gõ .pdp...")
        await asyncio.sleep(5)
        await message.channel.send(".pdp")
        print("⚡ Đã gửi: .pdp thành công!")

# Lắng nghe khi Bot Tu Tiên cập nhật/sửa tin nhắn Embed
@bot.event
async def on_message_edit(before, after):
    if is_breakthrough_msg(after):
        print("🎉 Phát hiện Embed cập nhật: ĐÃ ĐỦ ĐIỀU KIỆN ĐỘT PHÁ! Đang chờ 5s để gõ .pdp...")
        await asyncio.sleep(5)
        await after.channel.send(".pdp")
        print("⚡ Đã gửi: .pdp thành công!")

# -------------------------------------------------------------
# VÒNG LẶP GỬI LỆNH TỰ ĐỘNG (PCC -> PTL x50 -> PBQ -> PXQ)
# -------------------------------------------------------------
async def auto_loop():
    await bot.wait_until_ready()
    channel = bot.get_channel(TARGET_CHANNEL_ID) or await bot.fetch_channel(TARGET_CHANNEL_ID)
    
    if not channel:
        print(f"❌ Không tìm thấy channel ID: {TARGET_CHANNEL_ID}")
        return

    print(f"🚀 Tool đã kích hoạt tại kênh: [{channel.name}]")
    
    cycle_count = 1
    while not bot.is_closed():
        print(f"\n==========================================")
        print(f"🔄 BẮT ĐẦU CHU KỲ TỰ ĐỘNG THỨ {cycle_count}")
        print(f"==========================================")
        
        # 1. Gõ .pcc rồi chờ 11 phút
        await channel.send(".pcc")
        print(f"📌 Đã gửi: .pcc (Đang đếm lùi nghỉ 11 phút...)")
        await asyncio.sleep(WAIT_11M)
        
        # 2. Gõ .ptl 50 lần (mỗi lần cách nhau 16s)
        print(f"⚡ Bắt đầu tiến trình gõ .ptl {PTL_REPEAT_COUNT} lần...")
        for i in range(1, PTL_REPEAT_COUNT + 1):
            await channel.send(".ptl")
            print(f"   └─ [{i}/{PTL_REPEAT_COUNT}] Đã gửi: .ptl (Chờ {COOLDOWN_PTL}s)")
            await asyncio.sleep(COOLDOWN_PTL)
            
        # 3. Gõ .pbq sau khi xong 50 lần .ptl
        await channel.send(".pbq")
        print(f"📌 Đã gửi: .pbq (Đang đếm lùi nghỉ 19 phút...)")
        
        # 4. Chờ 19 phút
        await asyncio.sleep(WAIT_19M)
        
        # 5. Gõ .pxq hoàn tất vòng lặp
        await channel.send(".pxq")
        print(f"📌 Đã gửi: .pxq (Hoàn thành chu kỳ {cycle_count})")
        await asyncio.sleep(5)  # Chờ nhẹ 5s trước khi reset vòng mới
        
        cycle_count += 1

@bot.event
async def on_ready():
    print(f"🤖 Đã đăng nhập thành công: {bot.user}")
    # Chạy vòng lặp chính dưới dạng Background Task
    bot.loop.create_task(auto_loop())

if __name__ == "__main__":
    if not TOKEN:
        print("❌ Chưa có DISCORD_TOKEN trong Variables của Railway!")
    else:
        bot.run(TOKEN)
