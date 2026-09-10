import asyncio
import os
import discord
from discord.ext import commands

TOKEN = os.getenv("DISCORD_TOKEN")

TARGET_CHANNEL_ID = 1542547896052875314
TU_TIEN_BOT_ID = 1541798994051727442  # ID bot Tu Tiên

# --- THỜI GIAN COOLDOWN (TÍNH BẰNG GIÂY) ---
COOLDOWN_PTL = 16        # Cooldown giữa các lần .ptl (16s)
WAIT_PCC = 11 * 60       # .pcc hồi sau 11 phút
WAIT_PLV = 31 * 60       # .plv hồi sau 31 phút
WAIT_2M = 2 * 60         # Nghỉ 2 phút sau .pbq đợt 1
WAIT_21M = 21 * 60       # Nghỉ 21 phút ở cuối chu kỳ

bot = commands.Bot(command_prefix="!", self_bot=True)

is_tool_running = False
running_tasks = []

# -------------------------------------------------------------
# BỘ LẮNG NGHE QUÉT ĐỘT PHÁ (.pdp)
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
# TIẾN TRÌNH LẶP TỰ ĐỘNG THEO COOLDOWN ĐỘC LẬP
# -------------------------------------------------------------

# 1. Luồng tự động .pcc (11 phút gõ lại 1 lần)
async def pcc_loop(channel):
    try:
        while is_tool_running:
            await channel.send(".pcc")
            print("📌 [TIMER] Đã gửi: .pcc (Cooldown 11 phút...)")
            await asyncio.sleep(WAIT_PCC)
    except asyncio.CancelledError:
        pass

# 2. Luồng tự động .plv (31 phút gõ lại 1 lần)
async def plv_loop(channel):
    try:
        while is_tool_running:
            await channel.send(".plv")
            print("📌 [TIMER] Đã gửi: .plv (Cooldown 31 phút...)")
            await asyncio.sleep(WAIT_PLV)
    except asyncio.CancelledError:
        pass

# 3. Luồng cày .ptl chính
async def main_ptl_loop(channel):
    try:
        cycle = 1
        while is_tool_running:
            print(f"\n==========================================")
            print(f"🔄 BẮT ĐẦU CHU KỲ PTL THỨ {cycle}")
            print(f"==========================================")

            # Chạy .ptl đợt 1 (1 -> 25)
            for i in range(1, 26):
                if not is_tool_running: return
                await channel.send(".ptl")
                print(f"   └─ [{i}/50] Đã gửi: .ptl (Chờ {COOLDOWN_PTL}s)")
                await asyncio.sleep(COOLDOWN_PTL)

            # Mốc 25 lần -> .pbq -> Chờ 2p -> .pxq
            await channel.send(".pbq")
            print("📌 Đã gửi: .pbq mốc 25 lần (Chờ 2 phút...)")
            await asyncio.sleep(WAIT_2M)

            await channel.send(".pxq")
            print("📌 Đã gửi: .pxq (Tiếp tục .ptl đợt 2...)")
            await asyncio.sleep(COOLDOWN_PTL)

            # Chạy .ptl đợt 2 (26 -> 50)
            for i in range(26, 51):
                if not is_tool_running: return
                await channel.send(".ptl")
                print(f"   └─ [{i}/50] Đã gửi: .ptl (Chờ {COOLDOWN_PTL}s)")
                await asyncio.sleep(COOLDOWN_PTL)

            # Mốc 50 lần -> .pbq -> Nghỉ 21 phút
            await channel.send(".pbq")
            print("📌 Đã gửi: .pbq mốc 50 lần (Nghỉ 21 phút toàn bộ chu kỳ...)")
            await asyncio.sleep(WAIT_21M)

            cycle += 1
    except asyncio.CancelledError:
        pass

# -------------------------------------------------------------
# BỘ LỆNH ĐIỀU KHIỂN: !stl VA !xtl
# -------------------------------------------------------------
@bot.command()
async def stl(ctx):
    global is_tool_running, running_tasks
    if ctx.author.id != bot.user.id:
        return

    try:
        await ctx.message.delete()
    except Exception:
        pass

    if is_tool_running:
        print("⚠️ Tool đã và đang chạy rồi!")
        return

    channel = bot.get_channel(TARGET_CHANNEL_ID) or await bot.fetch_channel(TARGET_CHANNEL_ID)
    if not channel:
        print(f"❌ Không tìm thấy channel ID: {TARGET_CHANNEL_ID}")
        return

    is_tool_running = True
    
    # Khởi chạy đồng thời 3 luồng riêng biệt
    task1 = bot.loop.create_task(pcc_loop(channel))
    task2 = bot.loop.create_task(plv_loop(channel))
    task3 = bot.loop.create_task(main_ptl_loop(channel))
    
    running_tasks = [task1, task2, task3]
    print("🚀 ĐÃ KÍCH HOẠT: Đã bật tất cả Timer Cooldown chạy song song!")

@bot.command()
async def xtl(ctx):
    global is_tool_running, running_tasks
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
    for task in running_tasks:
        if not task.done():
            task.cancel()
    running_tasks.clear()
    
    print("🛑 ĐÃ TẮT: Đã hủy toàn bộ tiến trình chạy ngầm!")

@bot.event
async def on_ready():
    print(f"🤖 Đã đăng nhập thành công: {bot.user}")
    print("💡 Mặc định Tool đang TẮT. Gõ '!stl' để kích hoạt toàn bộ Cooldown!")

if __name__ == "__main__":
    if not TOKEN:
        print("❌ Chưa có DISCORD_TOKEN trong Variables của Railway!")
    else:
        bot.run(TOKEN)
