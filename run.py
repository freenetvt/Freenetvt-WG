import os
import shutil
import subprocess
import sys

BASE_DIR = "/data/data/com.termux/files/home/Freenetvt-WG"
SCAN_IPS = os.path.join(BASE_DIR, "scan_ips.py")
MAKE_CFGS = os.path.join(BASE_DIR, "scripts", "make_configs.py")
SSTP_SCRIPT = os.path.join(BASE_DIR, "scripts", "sstp_scan.py")
SSTP_SRC = os.path.join(BASE_DIR, "sstp_output")
SSTP_DST = "/sdcard/Download/Freenetvt-SSTP"
WG_DST = "/sdcard/Download/Freenetvt"

C_RESET = "\033[0m"
C_BOLD = "\033[1m"
C_CYAN = "\033[96m"
C_GREEN = "\033[92m"
C_YELLOW = "\033[93m"
C_RED = "\033[91m"
C_DIM = "\033[2m"

def clear_screen():
    os.system("clear")

def banner():
    print(f"{C_CYAN}{C_BOLD}╔══════════════════════════════════════════════╗{C_RESET}")
    print(f"{C_CYAN}{C_BOLD}║          ✦  F R E E N E T V T  ✦           ║{C_RESET}")
    print(f"{C_DIM}        WireGuard & Standalone SSTP Suite      {C_RESET}")
    print(f"{C_CYAN}{C_BOLD}╚══════════════════════════════════════════════╝{C_RESET}")

def menu():
    banner()
    print(f"  {C_GREEN}[1]{C_RESET} Scan Clean IPs        {C_DIM}(scan_ips.py){C_RESET}")
    print(f"  {C_GREEN}[2]{C_RESET} Build WireGuard         {C_DIM}(make_configs.py){C_RESET}")
    print(f"  {C_GREEN}[3]{C_RESET} Copy WG to Downloads    {C_DIM}(dl/WG){C_RESET}")
    print(f"  {C_CYAN}[4]{C_RESET} Update from GitHub      {C_DIM}(git pull){C_RESET}")
    print(f"  {C_YELLOW}[5]{C_RESET} Scan SSTP (VPN Gate)    {C_DIM}(sstp_output){C_RESET}")
    print(f"  {C_YELLOW}[6]{C_RESET} Save SSTP to Downloads  {C_DIM}(dl/SSTP){C_RESET}")
    print(f" {C_YELLOW}[7]{C_RESET} Scan CDN Fronting    {C_DIM}(cdn_scan.py){C_RESET}")
    print(f" {C_YELLOW}[8]{C_RESET} Save CDN to DL       {C_DIM}(dl/CDN){C_RESET}")
    print(f"  {C_RED}[0]{C_RESET} Exit")
    print(f"{C_CYAN}────────────────────────────────────────────────{C_RESET}")

def copy_wg():
    if not os.path.exists("/sdcard/Download"):
        os.system("termux-setup-storage")
    os.makedirs(WG_DST, exist_ok=True)
    count = 0
    for fname in ["scanned_ips.txt", "targets.txt", "working_configs.txt"]:
        src = os.path.join(BASE_DIR, fname)
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(WG_DST, fname))
            count += 1
    print(f"{C_GREEN}✔ {count} فایل وایرگارد در {WG_DST} ذخیره شد.{C_RESET}")

def save_sstp():
    if not os.path.exists("/sdcard/Download"):
        os.system("termux-setup-storage")
    os.makedirs(SSTP_DST, exist_ok=True)
    files = []
    if os.path.isdir(SSTP_SRC):
        files = [f for f in os.listdir(SSTP_SRC) if os.path.isfile(os.path.join(SSTP_SRC, f))]
    if not files:
        print(f"{C_YELLOW}⚠ هنوز فایل SSTP ساخته نشده؛ ابتدا گزینه [5] را بزنید.{C_RESET}")
        return
    for fname in files:
        shutil.copy2(os.path.join(SSTP_SRC, fname), os.path.join(SSTP_DST, fname))
    print(f"{C_GREEN}✔ {len(files)} فایل SSTP در {SSTP_DST} ذخیره شد.{C_RESET}")

# === CDN_SHIR_KHORSHID_MENU ===
def _run_cdn_menu_choice(choice):
    import subprocess, sys
    if choice == "7":
        subprocess.run([sys.executable, "scripts/cdn_forting_scan.py"], check=False)
        return True
    if choice == "8":
        subprocess.run([sys.executable, "scripts/copy_cdn_output.py"], check=False)
        return True
    return False


def main():
    while True:
        clear_screen()
        menu()
        choice = input(f"{C_BOLD}Select option > {C_RESET}").strip()
        if choice == "1":
            subprocess.run(["python", SCAN_IPS], cwd=BASE_DIR)
            input(f"{C_DIM}Enter برای بازگشت به منو...{C_RESET}")
        elif choice == "2":
            subprocess.run(["python", MAKE_CFGS], cwd=BASE_DIR)
            input(f"{C_DIM}Enter برای بازگشت به منو...{C_RESET}")
        elif choice == "3":
            copy_wg()
            input(f"{C_DIM}Enter برای بازگشت به منو...{C_RESET}")
        elif choice == "4":
            subprocess.run(["git", "pull"], cwd=BASE_DIR, check=False)
            input(f"{C_DIM}Enter برای بازگشت به منو...{C_RESET}")
        elif choice == "5":
            subprocess.run(["python", SSTP_SCRIPT], cwd=BASE_DIR)
            input(f"{C_DIM}Enter برای بازگشت به منو...{C_RESET}")
        elif choice == "6":
            save_sstp()
            input(f"{C_DIM}Enter برای بازگشت به منو...{C_RESET}")
        elif choice == "0":
            clear_screen()
            sys.exit(0)
        elif _run_cdn_menu_choice(choice):
            input(f"\n{C_DIM}Press Enter to continue...{C_RESET}")
        else:
            print(f"{C_RED}گزینه نامعتبر است.{C_RESET}")
            input(f"{C_DIM}Enter برای ادامه...{C_RESET}")

if __name__ == "__main__":
    main()

