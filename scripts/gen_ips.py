import random

def main():
    # تولید لیست نمونه آی‌پی و پورت (جایگزین منطق اسکن دلخواه خودتان کنید)
    prefixes = ["162.159.192.", "162.159.193.", "162.159.195."]
    ports = [500, 854, 903, 1074, 1701, 2408, 4500, 8319]
    targets = []

    for _ in range(50):
        ip = random.choice(prefixes) + str(random.randint(1, 254))
        port = random.choice(ports)
        targets.append(f"{ip}:{port}")

    with open("targets.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(targets) + "\n")

    print(f"تعداد {len(targets)} آی‌پی در فایل targets.txt ذخیره شد.")

if __name__ == "__main__":
    main()
