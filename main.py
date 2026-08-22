import requests
import time
import random

# ==================== CẤU HÌNH THÔNG TIN TẠI ĐÂY ====================

# 1. Điền Token của bạn vào đây
LIST_TOKENS = [
    "
]

# 2. DANH SÁCH KÊNH ĐỒNG BỘ CHUẨN 17 KÊNH
LIST_CHANNELS = [
    "1281154949077798912", "1302993772006609007", "1380893805162528878",
    "1229716774195433472", "1229716511401316404"
]

# Cấu hình thời gian chạy/nghỉ chủ động (tính bằng giây)
WORK_TIME_LIMIT = 30 * 60     # Chạy 30 phút = 1800 giây
REST_TIME_SCHEDULE = 5 * 60    # Nghỉ 5 phút = 300 giây

# ===================================================================

def check_and_rest_if_needed(start_time):
    """Kiểm tra nếu chạy đủ 30p thì nghỉ 5p rồi chạy tiếp"""
    elapsed = time.time() - start_time
    if elapsed >= WORK_TIME_LIMIT:
        # Tạo khoảng nghỉ ngẫu nhiên nhẹ từ 4.8 phút đến 5.2 phút để nhịp chạy tự nhiên hơn
        actual_rest = REST_TIME_SCHEDULE + random.randint(-12, 12)
        
        print(f"\n==================================================")
        print(f"☕ [NGHỈ GIẢI LAO CHỦ ĐỘNG] Đã hoạt động đủ 30 phút.")
        print(f"⌛ Tool tạm nghỉ {round(actual_rest / 60, 1)} phút để giảm tải đường truyền...")
        print(f"==================================================")
        
        time.sleep(actual_rest)
        
        print(f"\n🚀 [KHỞI ĐỘNG LẠI] Hết thời gian nghỉ! Tiếp tục quét đúng vị trí dở dang...")
        return time.time() # Reset lại mốc thời gian bắt đầu đợt mới
    return start_time

def drop_reaction(session, token, channel_id, message_id, emoji_format):
    url = f"https://discord.com/api/v9/channels/{channel_id}/messages/{message_id}/reactions/{emoji_format}/@me"
    
    headers = {
        "Authorization": token,
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept-Encoding": "gzip, deflate"  # Kích hoạt nén dữ liệu đường truyền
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
            print(f"        -> [ĐẠT GIỚI HẠN] Discord bắt nghỉ {retry_after}s...")
            time.sleep(retry_after)
            return drop_reaction(session, token, channel_id, message_id, emoji_format)
    except:
        pass
    return False

def get_current_user_id(session, token):
    url = "https://discord.com/api/v9/users/@me"
    headers = {"Authorization": token, "User-Agent": "Mozilla/5.0"}
    try:
        res = session.get(url, headers=headers, timeout=8)
        if res.status_code == 200:
            return res.json().get('id')
    except:
        pass
    return None

if __name__ == "__main__":
    print("=== KÍCH HOẠT TOOL: CHẠY 30P NGHỈ 5P (OPTIMIZED FOR DISCORD) ===")
    
    global_start_time = time.time()
    
    with requests.Session() as session:
        # Cấu hình kích thước bộ đệm kết nối tối ưu cho luồng chạy máy cá nhân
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
                    # Kiểm tra quỹ thời gian 30 phút trước mỗi đợt quét tin nhắn
                    global_start_time = check_and_rest_if_needed(global_start_time)
                    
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
                            try: retry_after = response.json().get("retry_after", 3)
                            except: retry_after = 3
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
                        
                        # Lọc thần tốc những tin nhắn thực sự có react ngay trên tầng RAM
                        valid_messages = [m for m in chunk if m.get('reactions')]
                        
                        for msg in valid_messages:
                            # Kiểm tra thời gian ngay trong lúc đang thả emoji
                            global_start_time = check_and_rest_if_needed(global_start_time)
                            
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
                                
                                # Delay ngẫu nhiên nhẹ nhàng giữa các lần thả
                                time.sleep(random.uniform(0.5, 0.55)) 
                        
                        before_id = chunk[-1]['id']
                        dot_quet += 1
                        
                        # Nghỉ nhẹ giữa các đợt quét
                        time.sleep(random.uniform(0.6, 0.65))
                        
                    except Exception as e:
                        time.sleep(2)
                        continue
                
                print(f"✅ Hoàn thành kênh {current_channel_id}.")
                time.sleep(1)
                    
    print("\n--------------------------------------------------")
    print("=== HOÀN THÀNH TOÀN BỘ DANH SÁCH CÁC KÊNH ===")
