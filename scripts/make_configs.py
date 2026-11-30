import base64
import os
import urllib.parse

def main():
    if not os.path.exists("targets.txt"):
        print("ابتدا گزینه تولید/اسکن آی‌پی را اجرا کنید تا targets.txt ساخته شود.")
        return

    with open("targets.txt", "r", encoding="utf-8") as f:
        endpoints = [line.strip() for line in f if line.strip()]

    # کلید و پارامتر نمونه؛ برای کانفیگ واقعی خودتان مقادیر اصلی را جایگزین کنید
    priv_key = urllib.parse.quote(base64.b64encode(os.urandom(32)).decode(), safe="")
    pub_key = urllib.parse.quote("bmXOC+1JFxEMF9dyiK2H5/1SUtzH0JuVo51h2wPfgyo=", safe="")

    configs = []
    for idx, ep in enumerate(endpoints, start=1):
        tag = urllib.parse.quote(f"𝑭𝒓𝒆𝒆𝒏𝒆𝒕𝒗𝒕 #{idx} - {ep}", safe="")
        uri = (
            f"wireguard://{priv_key}@{ep}"
            f"?address=172.16.0.2/32&mtu=1280&publickey={pub_key}#{tag}"
        )
        configs.append(uri)

    with open("working_configs.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(configs) + "\n")

    print(f"تعداد {len(configs)} کانفیگ در فایل working_configs.txt ذخیره شد.")

if __name__ == "__main__":
    main()
