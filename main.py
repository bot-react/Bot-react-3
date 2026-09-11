import asyncio
import os
import discord
from discord.ext import commands

TOKEN = os.getenv("DISCORD_TOKEN")

TARGET_CHANNEL_ID = 1542547896052875314
TU_TIEN_BOT_ID = 1541798994051727442  # ID bot Tu Tiên

# --- THỜI GIAN COOLDOWN (TÍNH BẰNG GIÂY) ---
COOLDOWN_CMD = 16        # Cooldown giữa các lệnh chính (.ptl, .plv, .pxq)
WAIT_2M = 2 * 60         # Nghỉ 2 phút sau .pbq ở mốc 25 lần
WAIT_21M = 21 * 60       # Nghỉ 21 phút
WAIT_31M = 31 * 60       # Nghỉ 31 phút

bot = commands.Bot(command_prefix="!", self_bot=True)

is_tool_running = False
auto_task = None
is_injured = False

# -------------------------------------------------------------
# HÀM NGHỈ CHUYÊN DỤNG (NGẮT NGAY LẬP TỨC KHI GÕ !XTL)
# -------------------------------------------------------------
async def smart_sleep(seconds):
    for _ in range(int(seconds)):
        if not is_tool_running:
            return False
        await asyncio.sleep(1)
    return True

# -------------------------------------------------------------
# HÀM BẮT THÔNG BÁO TỪ BOT TU TIÊN
# -------------------------------------------------------------
def check_bot_message(message, keyword):
    if message.author.id != TU_TIEN_BOT_ID or message.channel.id != TARGET_CHANNEL_ID:
        return False
        
    kw_lower = keyword.lower()
    
    if message.content and kw_lower in message.content.lower():
        return True

    if message.embeds:
        for embed in message.embeds:
            full_text = f"{embed.title or ''} {embed.description or ''} {embed.footer.text if embed.footer else ''}"
            for field in embed.fields:
                full_text += f" {field.name or ''} {field.value or ''}"
            if kw_lower in full_text.lower():
                return True
    return False

@bot.event
async def on_message(message):
    global is_injured
    await bot.process_commands(message)
    
    if not is_tool_running:
        return

    # 1. Quét Đột phá (.pdp 312)
    if check_bot_message(message, "Đã đủ điều kiện đột phá!"):
        print("🎉 Phát hiện ĐÃ ĐỦ ĐIỀU KIỆN ĐỘT PHÁ! Chờ 5s gửi .pdp 312...")
        if await smart_sleep(5):
            await message.channel.send(".pdp 312")
            print("⚡ Đã gửi: .pdp 312 thành công!")

    # 2. Quét Trọng thương
    if check_bot_message(message, "TRỌNG THƯƠNG"):
        print("💥 Phát hiện: BẠN BỊ TRỌNG THƯƠNG! Đang kích hoạt ngắt .ptower...")
        is_injured = True

@bot.event
async def on_message_edit(before, after):
    global is_injured
    if not is_tool_running:
        return

    if check_bot_message(after, "Đã đủ điều kiện đột phá!"):
        print("🎉 Phát hiện Embed cập nhật ĐỘT PHÁ! Chờ 5s gửi .pdp 312...")
        if await smart_sleep(5):
            await after.channel.send(".pdp 312")
            print("⚡ Đã gửi: .pdp 312 thành công!")

    if check_bot_message(after, "TRỌNG THƯƠNG"):
        print("💥 Phát hiện Embed cập nhật: BẠN BỊ TRỌNG THƯƠNG! Đang kích hoạt ngắt .ptower...")
        is_injured = True

# -------------------------------------------------------------
# VÒNG LẶP CHÍNH
# -------------------------------------------------------------
async def master_loop(channel):
    global is_injured
    try:
        cycle = 1
        while is_tool_running and not bot.is_closed():
            print(f"\n==========================================")
            print(f"🔄 BẮT ĐẦU CHU KỲ TỰ ĐỘNG THỨ {cycle}")
            print(f"==========================================")

            # 1. Mở đầu chu kỳ: Gõ .pcc rồi gõ .plv
            await channel.send(".pcc")
            print("📌 Đã gửi: .pcc")
            if not await smart_sleep(COOLDOWN_CMD): return

            await channel.send(".plv")
            print("📌 Đã gửi: .plv")
            if not await smart_sleep(COOLDOWN_CMD): return

            # 2. Gõ .ptl đợt 1 (1 -> 25)
            print("⚡ Bắt đầu .ptl đợt 1 (1 -> 25)...")
            for i in range(1, 26):
                if not is_tool_running: return
                await channel.send(".ptl")
                print(f"   └─ [{i}/50] Đã gửi: .ptl (Chờ {COOLDOWN_CMD}s)")
                if not await smart_sleep(COOLDOWN_CMD): return

            # 3. Mốc 25 lần -> .pbq -> Nghỉ 2p -> .pxq
            await channel.send(".pbq")
            print("📌 Đã gửi: .pbq mốc 25 lần (Chờ 2 phút...)")
            if not await smart_sleep(WAIT_2M): return

            await channel.send(".pxq")
            print("📌 Đã gửi: .pxq")
            if not await smart_sleep(COOLDOWN_CMD): return

            # 4. Gõ .ptl đợt 2 (26 -> 50)
            print("⚡ Bắt đầu .ptl đợt 2 (26 -> 50)...")
            for i in range(26, 51):
                if not is_tool_running: return
                await channel.send(".ptl")
                print(f"   └─ [{i}/50] Đã gửi: .ptl (Chờ {COOLDOWN_CMD}s)")
                if not await smart_sleep(COOLDOWN_CMD): return

            # 5. TIẾN TRÌNH LEO PTOWER (1 -> 50)
            print("🏰 Đủ 50 lần .ptl! Bắt đầu tiến trình leo .ptower (1 -> 50)...")
            is_injured = False  # Reset cờ trọng thương
            
            for floor in range(1, 51):
                if not is_tool_running: return
                
                if is_injured:
                    print(f"⚠️ Đã ngắt tiến trình leo .ptower ở tầng {floor-1} do bị TRỌNG THƯƠNG!")
                    break

                # Tầng 1-39 delay 1s, Tầng 40-50 delay 2s
                delay_tower = 1 if floor <= 39 else 2

                await channel.send(f".ptower {floor}")
                print(f"   └─ Đã gửi: .ptower {floor} (Delay {delay_tower}s)")
                if not await smart_sleep(delay_tower): return

            # 6. BẾ QUAN LẦN 1 (31P) -> BẾ QUAN LẦN 2 (21P) -> BẮT ĐẦU VÒNG MỚI
            # - Lần 1: pbq -> nghỉ 31p
            await channel.send(".pbq")
            print("🧘 [Bế quan 1] Đã gửi .pbq -> Nghỉ 31 phút...")
            if not await smart_sleep(WAIT_31M): return

            # - Lần 2: pbq -> nghỉ 21p
            await channel.send(".pbq")
            print("🧘 [Bế quan 2] Đã gửi .pbq -> Nghỉ 21 phút...")
            if not await smart_sleep(WAIT_21M): return

            print("⏰ Đã xong 2 đợt bế quan! Đang quay lại bắt đầu chu kỳ mới...")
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
