import requests
import time
import random
from urllib.parse import quote

# ==================== CẤU HÌNH THÔNG TIN TẠI ĐÂY ====================

# 1. Điền Token của bạn vào đây
LIST_TOKENS = [
    ""
]

# 2. DANH SÁCH KÊNH ĐỒNG BỘ CHUẨN 17 KÊNH
LIST_CHANNELS = [
    "1229716511401316404", "1229716774195433472",
    "1380893805162528878", "1302993772006609007", "1281154949077798912",
    "1281155099590135878", "1281155158922760273", "1281155174253199444",
    "1281155289625923676", "1281155308684574723", "1281163587011739710",
    "1281163648672337951", "1390281457297133719", "1447446885391667231",
    "1517564494224687246", "1517564515426898115", "1316193271894114314"
]

# Cấu hình các mốc thời gian (tính bằng giây)
TIME_2H  = 2 * 3600     # Mốc 2 tiếng = 7,200s
TIME_10H = 10 * 3600    # Mốc 10 tiếng = 36,000s
TIME_20H = 20 * 3600    # Mốc 20 tiếng = 72,000s

REST_15M = 15 * 60      # Nghỉ ngắn 15 phút = 900s
REST_30M = 30 * 60      # Nghỉ vừa 30 phút = 1,800s
REST_4H  = 4 * 3600     # Nghỉ lớn 4 tiếng = 14,400s

# Cấu hình thời gian cấp cứu khi dính Rate Limit lớn 429
HOURS_4_IN_SECONDS = 4 * 3600 

# ===================================================================

def check_and_rest_if_needed(start_2h, start_10h, start_20h):
    """Hàm quản lý 3 tầng thời gian nghỉ: 2h/15p, 10h/30p và 20h/4h"""
    now = time.time()
    
    # 1. Ưu tiên cao nhất: Kiểm tra mốc TỔNG 20 TIẾNG (Nghỉ 4 tiếng)
    if (now - start_20h) >= TIME_20H:
        print(f"\n==================================================")
        print(f"🛑 [NGHỈ ĐỊNH KỲ LỚN] Đã chạy TỔNG CỘNG 20 TIẾNG.")
        print(f"⌛ Tool tạm dừng 4 TIẾNG để reset hoàn toàn với Discord...")
        print(f"==================================================")
        
        time.sleep(REST_4H)
        
        print(f"\n🚀 [KHỞI ĐỘNG LẠI] Hết 4 tiếng nghỉ! Bắt đầu chu kỳ 24h mới...")
        # Reset toàn bộ các mốc thời gian
        return time.time(), time.time(), time.time()

    # 2. Kiểm tra mốc 10 TIẾNG (Nghỉ 30 phút)
    if (now - start_10h) >= TIME_10H:
        print(f"\n==================================================")
        print(f"☕ [NGHỈ CHU KỲ 10H] Đã hoạt động liên tục 10 tiếng.")
        print(f"⌛ Tool tạm dừng 30 PHÚT để xả tải...")
        print(f"==================================================")
        
        time.sleep(REST_30M)
        
        print(f"\n🚀 [KHỞI ĐỘNG LẠI] Hết 30 phút nghỉ! Tiếp tục quét vị trí cũ...")
        # Reset mốc 2h và mốc 10h, giữ nguyên mốc 20h
        return time.time(), time.time(), start_20h

    # 3. Kiểm tra mốc 2 TIẾNG (Nghỉ 15 phút)
    if (now - start_2h) >= TIME_2H:
        print(f"\n==================================================")
        print(f"☕ [NGHỈ NGẮN 2H] Đã hoạt động đủ 2 tiếng.")
        print(f"⌛ Tool tạm dừng 15 PHÚT...")
        print(f"==================================================")
        
        time.sleep(REST_15M)
        
        print(f"\n🚀 [KHỞI ĐỘNG LẠI] Hết 15 phút nghỉ! Tiếp tục quét...")
        # Reset mốc 2h, giữ nguyên mốc 10h và 20h
        return time.time(), start_10h, start_20h

    return start_2h, start_10h, start_20h

def drop_reaction(session, token, channel_id, message_id, raw_emoji_str):
    encoded_emoji = quote(raw_emoji_str) if "%" not in raw_emoji_str else raw_emoji_str
    url = f"https://discord.com/api/v9/channels/{channel_id}/messages/{message_id}/reactions/{encoded_emoji}/@me"
    
    headers = {
        "Authorization": token,
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept-Encoding": "gzip, deflate"
    }
    
    try:
        response = session.put(url, headers=headers, timeout=8)
        if response.status_code == 204:
            print(f"        -> [OK] Đã thả emoji thành công!")
            return True
        elif response.status_code == 429:
            try:
                retry_after = response.json().get("retry_after", 2)
            except:
                retry_after = 2
                
            if retry_after <= 10:
                print(f"        -> [LIMIT NGẮN] Discord bắt nghỉ {retry_after}s...")
                time.sleep(retry_after)
                return drop_reaction(session, token, channel_id, message_id, raw_emoji_str)
            else:
                print(f"\n[⚠️ CẢNH BÁO] Phát hiện RATE LIMIT lớn ({retry_after}s)!")
                print(f"[⌛ KÍCH HOẠT NGHỈ 4H] Tạm dừng 4 tiếng để xả Limit...")
                time.sleep(HOURS_4_IN_SECONDS)
                print(f"[🔄 KHỞI ĐỘNG LẠI] Đã hết 4 tiếng, tiếp tục gửi lại request!")
                return drop_reaction(session, token, channel_id, message_id, raw_emoji_str)
    except Exception:
        pass
    return False

def get_current_user_id(session, token):
    url = "https://discord.com/api/v9/users/@me"
    headers = {"Authorization": token, "User-Agent": "Mozilla/5.0"}
    try:
        res = session.get(url, headers=headers, timeout=8)
        if res.status_code == 200:
            return res.json().get('id')
    except Exception:
        pass
    return None

if __name__ == "__main__":
    print("=== KÍCH HOẠT TOOL: CHẠY 2H/15P - TỔNG 10H/30P - TỔNG 20H/4H ===")
    
    # Khởi tạo 3 mốc thời gian độc lập
    start_2h  = time.time()
    start_10h = time.time()
    start_20h = time.time()
    
    with requests.Session() as session:
        adapter = requests.adapters.HTTPAdapter(pool_connections=5, pool_maxsize=5)
        session.mount('https://', adapter)
        
        for account_index, token in enumerate(LIST_TOKENS):
            print(f"\n[*] Tài khoản [{account_index + 1}] đang kết nối...")
            
            my_id = get_current_user_id(session, token)
            if not my_id:
                print("[LỖI] Token sai hoặc hết hạn!")
                continue
                
            for current_channel_id in LIST_CHANNELS:
                print(f"\n==================================================")
                print(f"🎯 BẮT ĐẦU XỬ LÝ KÊNH ID: {current_channel_id}")
                print(f"==================================================")
                
                before_id = None
                dot_quet = 1
                
                while True:
                    # Kiếm tra các mốc nghỉ thời gian
                    start_2h, start_10h, start_20h = check_and_rest_if_needed(start_2h, start_10h, start_20h)
                    
                    url = f"https://discord.com/api/v9/channels/{current_channel_id}/messages?limit=100"
                    if before_id:
                        url += f"&before={before_id}"
                        
                    headers = {
                        "Authorization": token,
                        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                        "Accept-Encoding": "gzip, deflate"
                    }
                    
                    try:
                        response = session.get(url, headers=headers, timeout=8)
                        
                        if response.status_code == 429:
                            try:
                                retry_after = response.json().get("retry_after", 3)
                            except:
                                retry_after = 3
                                
                            if retry_after > 10:
                                print(f"\n[⚠️ CẢNH BÁO] Quét tin nhắn bị dính Limit lớn ({retry_after}s)!")
                                print(f"[⌛ KÍCH HOẠT NGHỈ 4H] Tạm dừng 4 tiếng...")
                                time.sleep(HOURS_4_IN_SECONDS)
                                print(f"[🔄 KHỞI ĐỘNG LẠI] Hết 4 tiếng, tiếp tục quét vị trí cũ!")
                            else:
                                time.sleep(retry_after)
                            continue
                            
                        if response.status_code != 200 or "application/json" not in response.headers.get("Content-Type", ""):
                            time.sleep(3)
                            continue
                            
                        chunk = response.json()
                        if not chunk:
                            print(f"[+] Kênh {current_channel_id}: ĐÃ QUÉT HẾT TOÀN BỘ TIN NHẮN!")
                            break
                            
                        print(f"[+] Kênh [{current_channel_id}] - ĐỢT {dot_quet}: Quét {len(chunk)} tin...")
                        
                        valid_messages = [m for m in chunk if m.get('reactions')]
                        
                        for msg in valid_messages:
                            # Kiểm tra mốc nghỉ ngay cả trong lúc đang duyệt từng tin nhắn
                            start_2h, start_10h, start_20h = check_and_rest_if_needed(start_2h, start_10h, start_20h)
                            
                            msg_id = msg['id']
                            
                            for r in msg['reactions']:
                                if r.get('me', False):
                                    continue
                                    
                                emoji_data = r['emoji']
                                if emoji_data.get('id'): 
                                    chosen_emoji = f"{emoji_data['name']}:{emoji_data['id']}"
                                else: 
                                    chosen_emoji = requests.utils.quote(emoji_data['name'])
                            
                                print(f"    [*] Thả emoji: [{emoji_data['name']}]")
                                drop_reaction(session, token, current_channel_id, msg_id, chosen_emoji)
                                
                                time.sleep(random.uniform(1.2, 2.0)) 
                        
                        before_id = chunk[-1]['id']
                        dot_quet += 1
                        
                        time.sleep(random.uniform(1.0, 2.0))
                        
                    except Exception:
                        time.sleep(2)
                        continue
                
                print(f"✅ Hoàn thành kênh {current_channel_id}.")
                time.sleep(random.uniform(0.5, 2.0))
                    
    print("\n--------------------------------------------------")
    print("=== HOÀN THÀNH TOÀN BỘ DANH SÁCH CÁC KÊNH ===")