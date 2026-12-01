import concurrent.futures
import os
import socket
import ssl
import threading
import time

OUT_DIR = "/data/data/com.termux/files/home/Freenetvt-WG/cdn_forting_output"
ALL_FILE = os.path.join(OUT_DIR, "cdn_forting_candidates.txt")
TOP5_FILE = os.path.join(OUT_DIR, "cdn_forting_top5.txt")
COMMA_FILE = os.path.join(OUT_DIR, "cdn_edge_comma.txt")


def build_cdn_edge_pool():
    prefixes = [
        "104.16.", "104.17.", "104.18.", "104.19.", "104.20.", "104.21.", "104.22.",
        "172.67.", "141.101.", "162.159.", "151.101.", "199.232.", "13.107."
    ]
    pool = []
    for p in prefixes:
        for third in (1, 2, 10, 20, 50, 100, 123, 150, 200):
            for fourth in (1, 14, 69, 96, 133):
                pool.append(f"{p}{third}.{fourth}")
    # حذف تکراری با حفظ ترتیب
    seen = set()
    unique = []
    for ip in pool:
        if ip not in seen:
            seen.add(ip)
            unique.append(ip)
    return unique


CDN_EDGE_IPS = build_cdn_edge_pool()
PORT = 443
TIMEOUT = 2.0
WORKERS = 40

C_RESET = "\033[0m"
C_BOLD = "\033[1m"
C_GREEN = "\033[38;5;46m"
C_GREEN_DIM = "\033[38;5;40m"
C_BEET = "\033[38;5;125m"
C_BEET_TEXT = "\033[38;5;161m"
C_CYAN = "\033[96m"
C_DIM = "\033[2m"

PRINT_LOCK = threading.Lock()


def render_box(ip, ok, ms=None):
    status_txt = f"{C_BOLD}{C_GREEN}{ms} ms{C_RESET}" if ok else f"{C_BEET_TEXT}TIMEOUT{C_RESET}"
    plain_inner = f" [CDN EDGE] {ip}:{PORT} "
    width = len(plain_inner)
    if ok:
        b = C_GREEN_DIM
        t = f"{C_BOLD}{C_GREEN}"
    else:
        b = C_BEET
        t = C_BEET_TEXT

    top = f"{b}╭{'─' * width}╮{C_RESET}"
    mid = f"{b}│{C_RESET}{t}{plain_inner}{C_RESET}{b}│{C_RESET}  {status_txt}"
    bot = f"{b}╰{'─' * width}╯{C_RESET}"
    with PRINT_LOCK:
        print(f"{top}\n{mid}\n{bot}", flush=True)


def probe_ip(ip):
    start = time.perf_counter()
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    try:
        with socket.create_connection((ip, PORT), timeout=TIMEOUT) as sock:
            sock.settimeout(TIMEOUT)
            with ctx.wrap_socket(sock, server_hostname=ip):
                ms = int((time.perf_counter() - start) * 1000)
                render_box(ip, True, ms)
                return (ms, ip)
    except Exception:
        render_box(ip, False)
        return None


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    print(f"{C_CYAN}{C_BOLD}=== Freenetvt CDN Fronting Scanner ({len(CDN_EDGE_IPS)} IPs) ==={C_RESET}")
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as ex:
        for res in ex.map(probe_ip, CDN_EDGE_IPS):
            if res is not None:
                results.append(res)
    results.sort(key=lambda x: x[0])

    all_lines = [f"{ip}:{PORT}  ({ms} ms)" for ms, ip in results]
    top5_lines = [f"{ip}:{PORT}  ({ms} ms)" for ms, ip in results[:5]]
    comma_str = ",".join(ip for _, ip in results)

    with open(ALL_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(all_lines) + ("\n" if all_lines else ""))
    with open(TOP5_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(top5_lines) + ("\n" if top5_lines else ""))
    with open(COMMA_FILE, "w", encoding="utf-8") as f:
        f.write(comma_str + ("\n" if comma_str else ""))

    print(f"\n{C_GREEN}{C_BOLD}✔ Responsive CDN Edge IPs: {len(results)} / {len(CDN_EDGE_IPS)}{C_RESET}")
    if comma_str:
        print(f"{C_GREEN}Comma-separated (for CDN Edge field):{C_RESET}\n{comma_str}")
    print(f"{C_DIM}Saved in: {OUT_DIR}{C_RESET}")


if __name__ == "__main__":
    main()
