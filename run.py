import os
import shutil
import subprocess
import sys

RESET = "\033[0m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RED = "\033[91m"

BASE_DIR = "/data/data/com.termux/files/home/Freenetvt-WG"
SSTP_SCRIPT = os.path.join(BASE_DIR, "scripts", "sstp_scan.py")
SSTP_SRC = os.path.join(BASE_DIR, "sstp_output")
SSTP_DST = "/sdcard/Download/Freenetvt-SSTP"

def show_menu():
    print(f"{CYAN}=== Freenetvt Tool ==={RESET}")
    print(f"{GREEN}  [1]{RESET} Scan clean IPs (targets.txt)")
    print(f"{GREEN}  [2]{RESET} Build WireGuard configs (working_configs.txt)")
    print(f"{GREEN}  [3]{RESET} Copy outputs to phone Download folder")
    print(f"{GREEN}  [4]{RESET} Update files from GitHub")
    print(f"{YELLOW}  [5]{RESET} Scan SSTP (VPN Gate)")
    print(f"{YELLOW}  [6]{RESET} Save SSTP to Downloads")
    print(f"{RED}  [0]{RESET} Exit")

def update_repo():
    subprocess.run(["git", "pull"], cwd=BASE_DIR, check=False)

def save_sstp_to_downloads():
    if not os.path.exists("/sdcard/Download"):
        os.system("termux-setup-storage")
    os.makedirs(SSTP_DST, exist_ok=True)
    copied = 0
    if os.path.isdir(SSTP_SRC):
        for fname in os.listdir(SSTP_SRC):
            src_file = os.path.join(SSTP_SRC, fname)
            if os.path.isfile(src_file):
                shutil.copy2(src_file, os.path.join(SSTP_DST, fname))
                copied += 1
    if copied:
        print(f"{GREEN}Saved {copied} SSTP file(s) to {SSTP_DST}{RESET}")
    else:
        print(f"{YELLOW}No SSTP scan files found yet. Run option [5] first.{RESET}")

def main():
    while True:
        show_menu()
        choice = input("Enter choice: ").strip()
        if choice == "1":
            for cand in ["scan.py", "scripts/scan.py", "scanner.py"]:
                fp = os.path.join(BASE_DIR, cand)
                if os.path.isfile(fp):
                    subprocess.run(["python", fp], cwd=BASE_DIR)
                    break
            else:
                print("Scanner script not found.")
        elif choice == "2":
            for cand in ["build.py", "scripts/build.py", "make_configs.py"]:
                fp = os.path.join(BASE_DIR, cand)
                if os.path.isfile(fp):
                    subprocess.run(["python", fp], cwd=BASE_DIR)
                    break
            else:
                print("Config builder script not found.")
        elif choice == "3":
            for cand in ["copy_to_download.py", "scripts/copy_to_download.py"]:
                fp = os.path.join(BASE_DIR, cand)
                if os.path.isfile(fp):
                    subprocess.run(["python", fp], cwd=BASE_DIR)
                    break
            else:
                print("Download copy script not found.")
        elif choice == "4":
            update_repo()
        elif choice == "5":
            if os.path.isfile(SSTP_SCRIPT):
                subprocess.run(["python", SSTP_SCRIPT], cwd=BASE_DIR)
            else:
                print("scripts/sstp_scan.py not found.")
        elif choice == "6":
            save_sstp_to_downloads()
        elif choice == "0":
            sys.exit(0)
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()
