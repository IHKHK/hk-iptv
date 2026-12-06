import json
import os
import requests

# --- 設定區 ---

# 上游 VOD 配置來源 (TVBox 格式)
# 每個來源: (名稱, 來源 URL 或本機路徑, 相對路徑 base URL)
VOD_SOURCES = [
    (
        "guoting",
        "https://framagit.org/guoting/bh/-/raw/main/api.json?ref_type=heads",
        "https://framagit.org/guoting/bh/-/raw/main/",
    ),
    (
        "duo",
        "duo/duo.json",
        "https://raw.githubusercontent.com/IHKHK/hk-iptv/main/duo/",
    ),
]

# 輸出檔案
VOD_OUTPUT = "vod.json"

# --- 邏輯區 ---

def load_source(source):
    """載入單一來源，回傳 config dict 或 None"""
    name, ref, base = source
    print(f"📥 正在載入 {name}: {ref}", flush=True)
    try:
        if ref.startswith("http"):
            response = requests.get(ref, timeout=60)
            response.raise_for_status()
            return response.json()
        with open(ref, encoding="utf-8") as f:
            return json.load(f)
    except (requests.RequestException, json.JSONDecodeError, OSError) as e:
        print(f"❌ {name} 載入失敗: {e}", flush=True)
        return None

def rewrite_relative(value, base):
    """把 ./開頭嘅相對路徑改寫成絕對 URL (保留 ;md5;... 等後綴)"""
    if isinstance(value, str) and value.startswith("./"):
        return base + value[2:]
    return value

def rewrite_entry(entry, base):
    """遞迴改寫 entry 內所有 ./ 相對路徑"""
    if isinstance(entry, dict):
        return {k: rewrite_entry(v, base) for k, v in entry.items()}
    if isinstance(entry, list):
        return [rewrite_entry(v, base) for v in entry]
    return rewrite_relative(entry, base)

def merge_configs(configs):
    """合併多個 config，sites/lives 串聯，其他欄位取第一個"""
    merged = {}
    sites = []
    lives = []
    for config, (_, _, base) in configs:
        if not isinstance(config, dict):
            continue
        if not merged:
            for key, value in config.items():
                if key in ("sites", "lives"):
                    continue
                merged[key] = rewrite_entry(value, base)
        for site in config.get("sites", []):
            sites.append(rewrite_entry(site, base))
        for life in config.get("lives", []):
            lives.append(rewrite_entry(life, base))

    merged["sites"] = sites
    if lives:
        merged["lives"] = lives
    return merged

def write_vod_json(config):
    with open(VOD_OUTPUT, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    print(f"✅ 已寫入 {VOD_OUTPUT}", flush=True)

if __name__ == "__main__":
    loaded = []
    for source in VOD_SOURCES:
        config = load_source(source)
        if config is not None:
            loaded.append((config, source))

    if not loaded:
        print("❌ 沒有任何來源載入成功。", flush=True)
        raise SystemExit(1)

    merged = merge_configs(loaded)
    write_vod_json(merged)
    print(
        f"🎉 完成！共 {len(merged.get('sites', []))} 個 VOD 站點"
        f"（{len(loaded)} 個來源合併）。",
        flush=True,
    )