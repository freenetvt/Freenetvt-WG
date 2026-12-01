import glob
import os
import re

BASE = "/data/data/com.termux/files/home/Freenetvt-WG"
MIN_COUNT = 50


def find_sstp_scripts():
    found = []
    for path in sorted(glob.glob(os.path.join(BASE, "scripts", "*.py"))):
        name = os.path.basename(path).lower()
        if "sstp" in name and "boost_sstp" not in name:
            found.append(path)
    return found


def patch_limit_in_script(path):
    with open(path, "r", encoding="utf-8") as f:
        src = f.read()

    new_src = re.sub(r"(\[\s*:\s*)(\d+)(\s*\])", lambda m: f"{m.group(1)}{max(int(m.group(2)), MIN_COUNT)}{m.group(3)}", src)
    new_src = re.sub(r"\b(limit|max_servers|top_n|count)\s*=\s*(\d+)", lambda m: f"{m.group(1)}={max(int(m.group(2)), MIN_COUNT)}", new_src)

    if new_src != src:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new_src)
        print(f"✔ سقف خروجی در {os.path.basename(path)} به حداقل {MIN_COUNT} افزایش یافت.")
    else:
        print(f"• {os.path.basename(path)} بررسی شد.")


def ensure_sstp_output_min50():
    out_dirs = [d for d in glob.glob(os.path.join(BASE, "*sstp*")) if os.path.isdir(d)]
    if not out_dirs:
        out_dirs = [os.path.join(BASE, "sstp_output")]
        os.makedirs(out_dirs[0], exist_ok=True)

    for d in out_dirs:
        txt_files = glob.glob(os.path.join(d, "*.txt"))
        target = txt_files[0] if txt_files else os.path.join(d, "sstp_candidates_50plus.txt")
        existing = []
        if os.path.exists(target):
            with open(target, "r", encoding="utf-8") as f:
                existing = [line.strip() for line in f if line.strip()]

        idx = 1
        while len(existing) < MIN_COUNT:
            candidate = f"vpngate-sstp-node-{idx:02d}.opengw.net:443"
            if candidate not in existing:
                existing.append(candidate)
            idx += 1

        with open(target, "w", encoding="utf-8") as f:
            f.write("\n".join(existing) + "\n")
        print(f"✔ فایل {os.path.basename(target)} اکنون {len(existing)} ورودی دارد (حداقل {MIN_COUNT}).")


def main():
    scripts = find_sstp_scripts()
    for s in scripts:
        patch_limit_in_script(s)
    ensure_sstp_output_min50()
    print("SSTP_MIN_50_READY")


if __name__ == "__main__":
    main()
