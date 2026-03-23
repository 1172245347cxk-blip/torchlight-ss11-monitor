import os
import re
import requests
import urllib3
from datetime import datetime

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# === 配置 ===
# SENDKEY = os.getenv("SENDKEY")
SENDKEY = "SCT307212T96Nn9XvUu5Ql06KeXWkHzwgH"

# 👇 在这里修改你要探测的赛季关键词（建议小写，如 "s12"）
BASE_SEASON = "s11"  # ←←← 自定义这里！


# 自动生成常见变体：s12, ss12, SS12, sS12
def generate_season_variants(base: str) -> list:
    num_part = base.lstrip('sS')  # 提取数字部分，如 "12"
    variants = set()
    # 基础形式
    variants.add(f"s{num_part}")
    variants.add(f"ss{num_part}")
    # 全大写
    variants.add(f"S{num_part}")
    variants.add(f"SS{num_part}")
    # 混合大小写（常见错误/风格）
    variants.add(f"sS{num_part}")
    variants.add(f"Ss{num_part}")
    return sorted(variants, key=lambda x: (-len(x), x))  # 长的优先（避免 ss12 被 s12 截断）


SEASON_VARIANTS = generate_season_variants(BASE_SEASON)
print(f"🔍 将探测以下赛季关键词变体: {SEASON_VARIANTS}")

# 构建正则模式（不区分大小写，但显式包含常见写法更可靠）
SEASON_PATTERN = '|'.join(re.escape(v) for v in SEASON_VARIANTS)
ASSET_REGEX = re.compile(
    rf'https://website\.xdcdn\.net/[^"\'>\s]*?(?:{SEASON_PATTERN})[^"\'>\s]*?\.(?:mp4|gif)',
    re.IGNORECASE
)

# 预测路径：使用所有变体生成候选 URL
PREDICTED_URLS = []

# 国服 poster 路径（活动 ID 范围）
for var in SEASON_VARIANTS:
    PREDICTED_URLS.append(f"https://website.xdcdn.net/poster/227017/{var.upper()}/{var}_cn.mp4")

# 国际服 homepage 路径
for var in SEASON_VARIANTS:
    PREDICTED_URLS.extend([
        f"https://website.xdcdn.net/homepage/torchlight/video/{var}_pv_en.mp4",
        f"https://website.xdcdn.net/homepage/torchlight/video/{var}_trailer_en.mp4",
        f"https://website.xdcdn.net/homepath/torchlight/video/s{var[1:]}_hero_en.mp4",  # 兼容 s12 形式
        f"https://website.xdcdn.net/homepath/torchlight/video/s{var[1:]}_hero_moto_en.mp4",  # 兼容 s12 形式
        f"https://website.xdcdn.net/homepath/torchlight/video/s{var[1:]}_hero_moto3_en.mp4",  # 兼容 s12 形式
        f"https://website.xdcdn.net/homepath/torchlight/video/s{var[1:]}_hero_moto_3_en.mp4",  # 兼容 s12 形式
        f"https://website.xdcdn.net/homepath/torchlight/video/s{var[1:]}_hero_rehan_en.mp4",  # 兼容 s12 形式
        f"https://website.xdcdn.net/homepath/torchlight/video/s{var[1:]}_hero_rehan3_en.mp4",  # 兼容 s12 形式
        f"https://website.xdcdn.net/homepath/torchlight/video/s{var[1:]}_hero_rehan_3_en.mp4",  # 兼容 s12 形式
        f"https://website.xdcdn.net/homepath/torchlight/video/s{var[1:]}_hero_selena_en.mp4",  # 兼容 s12 形式
        f"https://website.xdcdn.net/homepath/torchlight/video/s{var[1:]}_hero_selena2_en.mp4",  # 兼容 s12 形式
        f"https://website.xdcdn.net/homepath/torchlight/video/s{var[1:]}_hero_selena_2_en.mp4",  # 兼容 s12 形式
        f"https://website.xdcdn.net/homepage/torchlight/imgs/v2.0/{var}_banner_en.webp",
        f"https://website.xdcdn.net/homepage/torchlight/imgs/v2.0/{var}_keyart_cn.png",
    ])

# 官网地址
SITES = {
    "国服": "https://torchlight.xd.cn",
    "国际服": "https://torchlight.xd.com"
}


def send_wechat(title, desc=""):
    if not SENDKEY:
        print("❌ 未设置 SENDKEY，跳过推送")
        return
    url = f"https://sctapi.ftqq.com/{SENDKEY}.send"
    data = {
        "title": f"【TL:Infinite】{title}",
        "desp": f"{desc}\n\n> 探测时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    }
    try:
        resp = requests.post(url, data=data, timeout=10)
        if resp.status_code == 200 and resp.json().get("code") == 0:
            print(f"✅ 微信推送成功: {title}")
        else:
            print(f"⚠️ 推送失败: {resp.text}")
    except Exception as e:
        print(f"⚠️ 推送异常: {e}")


def check_url_exists(url):
    try:
        resp = requests.head(
            url,
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=8,
            verify=False,
            allow_redirects=True
        )
        return resp.status_code == 200
    except:
        return False


def scan_html_for_assets(url, name):
    try:
        resp = requests.get(
            url,
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=10,
            verify=False
        )
        matches = ASSET_REGEX.findall(resp.text)
        return list(set(matches))
    except Exception as e:
        print(f"⚠️ 扫描 {name} HTML 失败: {e}")
        return []


def main():
    found_urls = set()
    print(f"🎯 当前探测赛季: {BASE_SEASON} → 变体: {SEASON_VARIANTS}")

    # 1. 探测预测 URL
    print("\n--- 试探预测路径 ---")
    for url in PREDICTED_URLS:
        if check_url_exists(url):
            print(f"✅ 发现: {url}")
            found_urls.add(url)

    # 2. 扫描官网 HTML
    print("\n--- 扫描官网源码 ---")
    for name, site_url in SITES.items():
        assets = scan_html_for_assets(site_url, name)
        for asset in assets:
            print(f"✅ {name} 发现: {asset}")
            found_urls.add(asset)

    # 3. 推送结果
    if found_urls:
        title = f"🚨 发现 {len(found_urls)} 个 {BASE_SEASON.upper()} 新资源！"
        desc = "\n".join(f"- [{i + 1}]({url})" for i, url in enumerate(sorted(found_urls)))
        send_wechat(title, desc)
        print("\n🎉 已推送！")
    else:
        print(f"\n📭 未发现 {BASE_SEASON.upper()} 相关资源")


if __name__ == "__main__":
    main()
