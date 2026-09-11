import asyncio
import os
import discord
from discord.ext import commands

TOKEN = os.getenv("DISCORD_TOKEN")

TARGET_CHANNEL_ID = 1542547896052875314
TU_TIEN_BOT_ID = 1541798994051727442  # ID bot Tu Tiên

# --- THỜI GIAN COOLDOWN (TÍNH BẰNG GIÂY) ---
COOLDOWN_CMD = 16        # Cooldown giữa các lệnh chính (.ptl, .plv, .pxq) (16s)
DELAY_PTOWER = 1         # Delay giữa các lần gõ .ptower (1s)
WAIT_2M = 2 * 60         # Nghỉ 2 phút sau .pbq ở mốc 25 lần
WAIT_21M = 21 * 60       # Nghỉ 21 phút DỪNG TẤT CẢ ở cuối chu kỳ

bot = commands.Bot(command_prefix="!", self_bot=True)

is_tool_running = False
auto_task = None

# Biến cờ theo dõi trạng thái Trọng Thương khi leo Tower
is_injured = False

# -------------------------------------------------------------
# HÀM BẮT THÔNG BÁO TỪ BOT TU TIÊN (ĐỘT PHÁ & TRỌNG THƯƠNG)
# -------------------------------------------------------------
def check_bot_message(message, keyword):
    if message.author.id != TU_TIEN_BOT_ID or message.channel.id != TARGET_CHANNEL_ID:
        return False
        
    if keyword in message.content:
        return True

    if message.embeds:
        for embed in message.embeds:
            full_text = f"{embed.title or ''} {embed.description or ''}"
            for field in embed.fields:
                full_text += f" {field.name} {field.value}"
            if keyword in full_text:
                return True
    return False

@bot.event
async def on_message(message):
    global is_injured
    await bot.process_commands(message)
    if not is_tool_running:
        return

    # 1. Quét Đột phá (.pdp)
    if check_bot_message(message, "Đã đủ điều kiện đột phá!"):
        print("🎉 Phát hiện ĐÃ ĐỦ ĐIỀU KIỆN ĐỘT PHÁ! Chờ 5s gửi .pdp...")
        await asyncio.sleep(5)
        await message.channel.send(".pdp")
        print("⚡ Đã gửi: .pdp thành công!")

    # 2. Quét Trọng thương khi leo Tower
    if check_bot_message(message, "Bạn bị TRỌNG THƯƠNG! Hồi phục sau 10 phút"):
        print("💥 Phát hiện: BẠN BỊ TRỌNG THƯƠNG! Đang kích hoạt ngắt .ptower...")
        is_injured = True

@bot.event
async def on_message_edit(before, after):
    global is_injured
    if not is_tool_running:
        return

    # 1. Quét Đột phá (.pdp)
    if check_bot_message(after, "Đã đủ điều kiện đột phá!"):
        print("🎉 Phát hiện Embed cập nhật ĐỘT PHÁ! Chờ 5s gửi .pdp...")
        await asyncio.sleep(5)
        await after.channel.send(".pdp")
        print("⚡ Đã gửi: .pdp thành công!")

    # 2. Quét Trọng thương khi leo Tower
    if check_bot_message(after, "Bạn bị TRỌNG THƯƠNG! Hồi phục sau 10 phút"):
        print("💥 Phát hiện Embed cập nhật: BẠN BỊ TRỌNG THƯƠNG! Đang kích hoạt ngắt .ptower...")
        is_injured = True

# -------------------------------------------------------------
# VÒNG LẶP CHÍNH CHUẨN ĐÉT TRẬT TỰ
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

            # 5. TIẾN TRÌNH LEO PTOWER (1 -> 50) TRƯỚC KHÍ PBQ
            print("🏰 Đủ 50 lần .ptl! Bắt đầu tiến trình leo .ptower (1 -> 50)...")
            is_injured = False  # Reset cờ trọng thương
            
            for floor in range(1, 51):
                if not is_tool_running: return
                
                # Nếu phát hiện bị Trọng Thương thì lập tức nhảy khỏi vòng lặp leo tower
                if is_injured:
                    print(f"⚠️ Đã ngắt tiến trình leo .ptower ở tầng {floor-1} do bị TRỌNG THƯƠNG!")
                    break

                await channel.send(f".ptower {floor}")
                print(f"   └─ Đã gửi: .ptower {floor} (Delay {DELAY_PTOWER}s)")
                await asyncio.sleep(DELAY_PTOWER)

            # 6. Mốc sau Tower -> .pbq -> DỪNG MỌI THỨ TRONG 21 PHÚT
            await channel.send(".pbq")
            print("🛑 Hoàn thành Tower / Trọng Thương -> Đã gửi .pbq (Nghỉ 21 phút toàn bộ chu kỳ...)")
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
