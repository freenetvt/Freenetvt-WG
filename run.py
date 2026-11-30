import os
import shutil
import subprocess

REPO_RAW_BASE = "https://raw.githubusercontent.com/freenetvt/Freenetvt-WG/main"

CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
BOLD = "\033[1m"
RESET = "\033[0m"


def clear():
    os.system("clear")


def run_py(path):
    if os.path.exists(path):
        subprocess.run(["python", path])
    else:
        print(f"{RED}File not found: {path}{RESET}")


def export_to_downloads():
    dl_dir = os.path.expanduser("~/storage/downloads")
    os.makedirs(dl_dir, exist_ok=True)
    copied = False
    for src, dst in [("targets.txt", "scanned_ips.txt"), ("working_configs.txt", "wg_configs.txt")]:
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(dl_dir, dst))
            print(f"{GREEN}Saved to Download as: {dst}{RESET}")
            copied = True
    if not copied:
        print(f"{YELLOW}No output files found to copy yet.{RESET}")


def update_files():
    files = ["run.py", "scripts/gen_ips.py", "scripts/make_configs.py"]
    os.makedirs("scripts", exist_ok=True)
    for rel in files:
        url = f"{REPO_RAW_BASE}/{rel}"
        res = subprocess.run(["curl", "-sL", url, "-o", rel])
        status = "Updated" if res.returncode == 0 else "Download error"
        print(f"{rel}: {status}")


while True:
    clear()
    print(f"{CYAN}{BOLD}╔══════════════════════════════════════════════╗")
    print(f"║              ✦  𝑭𝒓𝒆𝒆𝒏𝒆𝒕𝒗𝒕  ✦               ║")
    print(f"╠══════════════════════════════════════════════╣{RESET}")
    print(f"{GREEN}  [1]{RESET} Scan clean IPs (targets.txt)")
    print(f"{GREEN}  [2]{RESET} Build WireGuard configs (working_configs.txt)")
    print(f"{GREEN}  [3]{RESET} Copy outputs to phone Download folder")
    print(f"{YELLOW}  [5] Scan SSTP (VPN Gate)
[6] Save SSTP to Downloads
[4]{RESET} Update files from GitHub")
print("[5] Scan SSTP (VPN Gate)")
print("[6] Save SSTP to Downloads")
    print(f"{RED}  [0]{RESET} Exit")
    print(f"{CYAN}{BOLD}╚══════════════════════════════════════════════╝{RESET}")

    choice = input(f"\n{BOLD}Enter choice: {RESET}").strip()

    if choice == "1":
        run_py("scripts/gen_ips.py")
        input(f"\n{YELLOW}Press Enter to continue...{RESET}")
    elif choice == "2":
        run_py("scripts/make_configs.py")
        input(f"\n{YELLOW}Press Enter to continue...{RESET}")
    elif choice == "3":
        export_to_downloads()
        input(f"\n{YELLOW}Press Enter to continue...{RESET}")
    elif choice == "4":
        update_files()
        input(f"\n{YELLOW}Press Enter to continue...{RESET}")
    elif choice == "0":
        break

if "choice" in locals() and str(choice).strip() == "5":
    import subprocess
    subprocess.run(["python", "scripts/sstp_scan.py"])
elif "choice" in locals() and str(choice).strip() == "6":
    import os, shutil
    src_dir = "/data/data/com.termux/files/home/Freenetvt-WG/sstp_output"
    dst_dir = "/sdcard/Download/Freenetvt-SSTP"
    if not os.path.exists("/sdcard/Download"):
        os.system("termux-setup-storage")
    os.makedirs(dst_dir, exist_ok=True)
    copied = 0
    if os.path.isdir(src_dir):
        for fname in os.listdir(src_dir):
            src_file = os.path.join(src_dir, fname)
            if os.path.isfile(src_file):
                shutil.copy2(src_file, os.path.join(dst_dir, fname))
                copied += 1
    if copied:
        print(f"Saved {copied} SSTP file(s) to {dst_dir}")
    else:
        print("No SSTP scan files found yet. Run option [5] first.")

if str(locals().get("choice","")).strip()=="5":
 import subprocess; subprocess.run(["python","scripts/sstp_scan.py"])
elif str(locals().get("choice","")).strip()=="6":
 import os,shutil; src="scripts/../sstp_output"; dst="/sdcard/Download/Freenetvt-SSTP"; os.makedirs(dst,exist_ok=True); [shutil.copy2(os.path.join(src,f),os.path.join(dst,f)) for f in os.listdir(src)] if os.path.isdir(src) else None; print("Done SSTP copy")

if str(locals().get("choice", "")).strip() == "5":
    import subprocess
    subprocess.run(["python", "/data/data/com.termux/files/home/Freenetvt-WG/scripts/sstp_scan.py"])
elif str(locals().get("choice", "")).strip() == "6":
    import os, shutil
    src_dir = "/data/data/com.termux/files/home/Freenetvt-WG/sstp_output"
    dst_dir = "/sdcard/Download/Freenetvt-SSTP"
    if not os.path.exists("/sdcard/Download"):
        os.system("termux-setup-storage")
    os.makedirs(dst_dir, exist_ok=True)
    copied = 0
    if os.path.isdir(src_dir):
        for fname in os.listdir(src_dir):
            fp = os.path.join(src_dir, fname)
            if os.path.isfile(fp):
                shutil.copy2(fp, os.path.join(dst_dir, fname))
                copied += 1
    print(f"Saved {copied} SSTP file(s) to {dst_dir}" if copied else "No SSTP scan files found yet. Run option [5] first.")
