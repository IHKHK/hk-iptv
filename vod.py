import json
import requests

# --- 設定區 ---

# 上游 VOD 配置來源 (TVBox 格式)
VOD_SOURCE = "https://framagit.org/guoting/bh/-/raw/main/api.json?ref_type=heads"

# 輸出檔案
VOD_OUTPUT = "vod.json"

# --- 邏輯區 ---

def fetch_vod_config():
    """抓取上游 VOD 配置並回傳 dict"""
    print(f"📥 正在抓取 VOD 配置: {VOD_SOURCE}", flush=True)
    try:
        response = requests.get(VOD_SOURCE, timeout=60)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"❌ 抓取失敗: {e}", flush=True)
        return None

    try:
        config = response.json()
    except json.JSONDecodeError as e:
        print(f"❌ JSON 解析失敗: {e}", flush=True)
        return None

    return config

def validate_config(config):
    """驗證配置結構，回傳 (ok, sites_count)"""
    if not isinstance(config, dict):
        return False, 0
    sites = config.get("sites")
    if not isinstance(sites, list):
        return False, 0
    return True, len(sites)

def write_vod_json(config):
    """寫入 vod.json (保留原結構，pretty print)"""
    with open(VOD_OUTPUT, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=4)
    print(f"✅ 已寫入 {VOD_OUTPUT}", flush=True)

if __name__ == "__main__":
    config = fetch_vod_config()
    if config is None:
        raise SystemExit(1)

    ok, count = validate_config(config)
    if not ok:
        print("❌ 配置缺少有效的 sites 陣列。", flush=True)
        raise SystemExit(1)

    write_vod_json(config)
    print(f"🎉 完成！共 {count} 個 VOD 站點。", flush=True)