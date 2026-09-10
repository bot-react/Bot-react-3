import asyncio
import os
import discord
from discord.ext import commands

TOKEN = os.getenv("DISCORD_TOKEN")

TARGET_CHANNEL_ID = 1542547896052875314
TU_TIEN_BOT_ID = 1541798994051727442  # ID con bot Tu Tiên

# --- CẤU HÌNH THỜI GIAN ---
COOLDOWN_PTL = 16        # Cooldown giữa các lần gõ .ptl (16s)
WAIT_11M = 11 * 60       # 11 phút sau .pcc (660s)
WAIT_2M = 2 * 60         # 2 phút sau .pbq ở mốc 25 lần (120s)
WAIT_21M = 21 * 60       # 21 phút nghỉ hoàn toàn ở cuối chu kỳ (1260s)

bot = commands.Bot(command_prefix="!", self_bot=True)

# BIẾN TRẠNG THÁI BẬT / TẮT TOOL
is_tool_running = False
auto_task = None

# -------------------------------------------------------------
# HÀM BẮT THÔNG BÁO ĐỘT PHÁ TỪ BOT TU TIÊN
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
    # Cần xử lý commands trước để nhận diện lệnh !stl và !xtl
    await bot.process_commands(message)

    # Nếu tool đang TẮT thì không thực hiện quét đột phá
    if not is_tool_running:
        return

    if is_breakthrough_msg(message):
        print("🎉 Phát hiện ĐÃ ĐỦ ĐIỀU KIỆN ĐỘT PHÁ! Đang chờ 5s để gõ .pdp...")
        await asyncio.sleep(5)
        await message.channel.send(".pdp")
        print("⚡ Đã gửi: .pdp thành công!")

# Lắng nghe khi Bot Tu Tiên cập nhật/sửa tin nhắn Embed
@bot.event
async def on_message_edit(before, after):
    if not is_tool_running:
        return

    if is_breakthrough_msg(after):
        print("🎉 Phát hiện Embed cập nhật: ĐÃ ĐỦ ĐIỀU KIỆN ĐỘT PHÁ! Đang chờ 5s để gõ .pdp...")
        await asyncio.sleep(5)
        await after.channel.send(".pdp")
        print("⚡ Đã gửi: .pdp thành công!")

# -------------------------------------------------------------
# VÒNG LẶP GỬI LỆNH TỰ ĐỘNG
# -------------------------------------------------------------
async def auto_loop():
    channel = bot.get_channel(TARGET_CHANNEL_ID) or await bot.fetch_channel(TARGET_CHANNEL_ID)
    
    if not channel:
        print(f"❌ Không tìm thấy channel ID: {TARGET_CHANNEL_ID}")
        return

    cycle_count = 1
    try:
        while is_tool_running and not bot.is_closed():
            print(f"\n==========================================")
            print(f"🔄 BẮT ĐẦU CHU KỲ TỰ ĐỘNG THỨ {cycle_count}")
            print(f"==========================================")
            
            # 1. Gõ .pcc rồi chờ 11 phút
            await channel.send(".pcc")
            print("📌 Đã gửi: .pcc (Chờ 11 phút...)")
            await asyncio.sleep(WAIT_11M)
            
            # 2. Gõ .plv
            await channel.send(".plv")
            print("📌 Đã gửi: .plv (Chuyển tiếp sang .ptl đợt 1...)")
            await asyncio.sleep(COOLDOWN_PTL)
            
            # 3. Gõ .ptl đợt 1 (lần 1 -> 25)
            print("⚡ Bắt đầu .ptl đợt 1 (lần 1 -> 25)...")
            for i in range(1, 26):
                await channel.send(".ptl")
                print(f"   └─ [{i}/50] Đã gửi: .ptl (Chờ {COOLDOWN_PTL}s)")
                await asyncio.sleep(COOLDOWN_PTL)
                
            # 4. Đủ 25 lần -> Gõ .pbq -> Chờ 2 phút -> Gõ .pxq
            await channel.send(".pbq")
            print("📌 Đã gửi: .pbq ở mốc 25 lần (Chờ 2 phút...)")
            await asyncio.sleep(WAIT_2M)
            
            await channel.send(".pxq")
            print("📌 Đã gửi: .pxq (Tiếp tục .ptl đợt 2...)")
            await asyncio.sleep(COOLDOWN_PTL)
            
            # 5. Gõ .ptl đợt 2 (lần 26 -> 50)
            print("⚡ Bắt đầu .ptl đợt 2 (lần 26 -> 50)...")
            for i in range(26, 51):
                await channel.send(".ptl")
                print(f"   └─ [{i}/50] Đã gửi: .ptl (Chờ {COOLDOWN_PTL}s)")
                await asyncio.sleep(COOLDOWN_PTL)
                
            # 6. Đủ 50 lần -> Gõ .pbq -> Khóa lệnh & Nghỉ hoàn toàn 21 phút
            await channel.send(".pbq")
            print("📌 Đã gửi: .pbq ở mốc 50 lần (KHÓA LỆNH - Nghỉ hoàn toàn 21 phút...)")
            await asyncio.sleep(WAIT_21M)
            
            cycle_count += 1
    except asyncio.CancelledError:
        print("🛑 Tiến trình auto_loop đã bị hủy bỏ thành công.")

# -------------------------------------------------------------
# BỘ LỆNH ĐIỀU KHIỂN: !stl VA !xtl (TỰ ĐỘNG XÓA TIN NHẮN LỆNH)
# -------------------------------------------------------------
@bot.command()
async def stl(ctx):
    global is_tool_running, auto_task
    if ctx.author.id != bot.user.id:
        return

    # Tự động xóa tin nhắn "!stl" vừa gõ
    try:
        await ctx.message.delete()
    except Exception as e:
        print(f"⚠️ Không thể xóa tin nhắn !stl: {e}")

    if is_tool_running:
        print("⚠️ Tool đã và đang chạy rồi!")
        return

    is_tool_running = True
    auto_task = bot.loop.create_task(auto_loop())
    print("🚀 ĐÃ KÍCH HOẠT: Tool đã BẬT và bắt đầu chạy vòng lặp!")

@bot.command()
async def xtl(ctx):
    global is_tool_running, auto_task
    if ctx.author.id != bot.user.id:
        return

    # Tự động xóa tin nhắn "!xtl" vừa gõ
    try:
        await ctx.message.delete()
    except Exception as e:
        print(f"⚠️ Không thể xóa tin nhắn !xtl: {e}")

    if not is_tool_running:
        print("⚠️ Tool hiện tại đang TẮT sẵn rồi!")
        return

    is_tool_running = False
    if auto_task and not auto_task.done():
        auto_task.cancel()
        auto_task = None
    print("🛑 ĐÃ TẮT: Tool đã DỪNG toàn bộ vòng lặp và quét đột phá!")

@bot.event
async def on_ready():
    print(f"🤖 Đã đăng nhập thành công: {bot.user}")
    print("💡 Mặc định Tool đang TẮT. Hãy gõ '!stl' trong Discord để BẬT tool nhé!")

if __name__ == "__main__":
    if not TOKEN:
        print("❌ Chưa có DISCORD_TOKEN trong Variables của Railway!")
    else:
        bot.run(TOKEN)
