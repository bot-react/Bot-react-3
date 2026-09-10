import asyncio
import os
import discord
from discord.ext import commands

TOKEN = os.getenv("DISCORD_TOKEN")

TARGET_CHANNEL_ID = 1542547896052875314
TU_TIEN_BOT_ID = 1541798994051727442  # ID bot Tu Tiên

# --- THỜI GIAN COOLDOWN (TÍNH BẰNG GIÂY) ---
COOLDOWN_CMD = 16        # Cooldown giữa các lệnh gõ (.ptl, .plv, .pxq) (16s)
WAIT_2M = 2 * 60         # Nghỉ 2 phút sau .pbq ở mốc 25 lần
WAIT_21M = 21 * 60       # Nghỉ 21 phút DỪNG TẤT CẢ ở cuối chu kỳ

bot = commands.Bot(command_prefix="!", self_bot=True)

is_tool_running = False
auto_task = None

# -------------------------------------------------------------
# BỘ LẮNG NGHE QUÉT ĐỘT PHÁ (.pdp) - CHẠY 24/7 ĐỘC LẬP
# -------------------------------------------------------------
def is_breakthrough_msg(message):
    if message.author.id != TU_TIEN_BOT_ID or message.channel.id != TARGET_CHANNEL_ID:
        return False
        
    if "Đã đủ điều kiện đột phá!" in message.content:
        return True

    if message.embeds:
        for embed in message.embeds:
            full_text = f"{embed.title or ''} {embed.description or ''}"
            for field in embed.fields:
                full_text += f" {field.name} {field.value}"
            if "Đã đủ điều kiện đột phá!" in full_text:
                return True
    return False

@bot.event
async def on_message(message):
    await bot.process_commands(message)
    if not is_tool_running:
        return

    if is_breakthrough_msg(message):
        print("🎉 Phát hiện ĐÃ ĐỦ ĐIỀU KIỆN ĐỘT PHÁ! Chờ 5s gửi .pdp...")
        await asyncio.sleep(5)
        await message.channel.send(".pdp")
        print("⚡ Đã gửi: .pdp thành công!")

@bot.event
async def on_message_edit(before, after):
    if not is_tool_running:
        return

    if is_breakthrough_msg(after):
        print("🎉 Phát hiện Embed cập nhật ĐỘT PHÁ! Chờ 5s gửi .pdp...")
        await asyncio.sleep(5)
        await after.channel.send(".pdp")
        print("⚡ Đã gửi: .pdp thành công!")

# -------------------------------------------------------------
# VÒNG LẶP CHÍNH CHUẨN ĐÉT TRẬT TỰ
# -------------------------------------------------------------
async def master_loop(channel):
    try:
        cycle = 1
        while is_tool_running and not bot.is_closed():
            print(f"\n==========================================")
            print(f"🔄 BẮT ĐẦU CHU KỲ TỰ ĐỘNG THỨ {cycle}")
            print(f"==========================================")

            # 1. Mở đầu chu kỳ: Gõ .pcc rồi gõ .plv
            await channel.send(".pcc")
            print("📌 Đã gửi: .pcc")
            await asyncio.sleep(COOLDOWN_CMD)

            await channel.send(".plv")
            print("📌 Đã gửi: .plv")
            await asyncio.sleep(COOLDOWN_CMD)

            # 2. Gõ .ptl đợt 1 (1 -> 25)
            print("⚡ Bắt đầu .ptl đợt 1 (1 -> 25)...")
            for i in range(1, 26):
                if not is_tool_running: return
                await channel.send(".ptl")
                print(f"   └─ [{i}/50] Đã gửi: .ptl (Chờ {COOLDOWN_CMD}s)")
                await asyncio.sleep(COOLDOWN_CMD)

            # 3. Mốc 25 lần -> .pbq -> Nghỉ 2p -> .pxq
            await channel.send(".pbq")
            print("📌 Đã gửi: .pbq mốc 25 lần (Chờ 2 phút...)")
            await asyncio.sleep(WAIT_2M)

            await channel.send(".pxq")
            print("📌 Đã gửi: .pxq")
            await asyncio.sleep(COOLDOWN_CMD)

            # 4. Gõ .ptl đợt 2 (26 -> 50)
            print("⚡ Bắt đầu .ptl đợt 2 (26 -> 50)...")
            for i in range(26, 51):
                if not is_tool_running: return
                await channel.send(".ptl")
                print(f"   └─ [{i}/50] Đã gửi: .ptl (Chờ {COOLDOWN_CMD}s)")
                await asyncio.sleep(COOLDOWN_CMD)

            # 5. Mốc 50 lần -> .pbq -> DỪNG MỌI THỨ TRONG 21 PHÚT
            await channel.send(".pbq")
            print("🛑 [MỐC 50 LẦN] Đã gửi .pbq - KHÓA LỆNH DỪNG MỌI THỨ TRONG 21 PHÚT...")
            await asyncio.sleep(WAIT_21M)

            print("⏰ Đã hết 21 phút nghỉ! Đang khởi động lại chu kỳ mới...")
            cycle += 1
    except asyncio.CancelledError:
        print("🛑 Tiến trình master_loop đã bị hủy bỏ.")

# -------------------------------------------------------------
# BỘ LỆNH ĐIỀU KHIỂN: !stl VA !xtl
# -------------------------------------------------------------
@bot.command()
async def stl(ctx):
    global is_tool_running, auto_task
    if ctx.author.id != bot.user.id:
        return

    try:
        await ctx.message.delete()
    except Exception:
        pass

    if is_tool_running or (auto_task and not auto_task.done()):
        print("⚠️ Tool đã và đang chạy rồi!")
        return

    channel = bot.get_channel(TARGET_CHANNEL_ID) or await bot.fetch_channel(TARGET_CHANNEL_ID)
    if not channel:
        print(f"❌ Không tìm thấy channel ID: {TARGET_CHANNEL_ID}")
        return

    is_tool_running = True
    auto_task = bot.loop.create_task(master_loop(channel))
    print("🚀 ĐÃ KÍCH HOẠT: Đã bật vòng lặp cày cấp tự động!")

@bot.command()
async def xtl(ctx):
    global is_tool_running, auto_task
    if ctx.author.id != bot.user.id:
        return

    try:
        await ctx.message.delete()
    except Exception:
        pass

    if not is_tool_running:
        print("⚠️ Tool hiện tại đang TẮT sẵn rồi!")
        return

    is_tool_running = False
    if auto_task and not auto_task.done():
        auto_task.cancel()
        auto_task = None
    
    print("🛑 ĐÃ TẮT: Đã hủy toàn bộ tiến trình!")

@bot.event
async def on_ready():
    print(f"🤖 Đã đăng nhập thành công: {bot.user}")
    print("💡 Mặc định Tool đang TẮT. Gõ '!stl' để kích hoạt!")

if __name__ == "__main__":
    if not TOKEN:
        print("❌ Chưa có DISCORD_TOKEN trong Variables của Railway!")
    else:
        bot.run(TOKEN)
