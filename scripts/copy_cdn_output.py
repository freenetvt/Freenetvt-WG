import os
import shutil

SRC_DIR = "/data/data/com.termux/files/home/Freenetvt-WG/cdn_forting_output"
DST_DIR = "/sdcard/Download/Freenetvt-CDN"


def main():
    if not os.path.isdir(SRC_DIR):
        print("پوشه cdn_forting_output هنوز ساخته نشده است. ابتدا گزینه 7 را بزنید.")
        return
    os.makedirs(DST_DIR, exist_ok=True)
    copied = 0
    for name in sorted(os.listdir(SRC_DIR)):
        src_path = os.path.join(SRC_DIR, name)
        if os.path.isfile(src_path):
            shutil.copy2(src_path, os.path.join(DST_DIR, name))
            copied += 1
    print(f"✔ {copied} فایل خروجی CDN در {DST_DIR} ذخیره شد.")


if __name__ == "__main__":
    main()
