import ipaddress
import random
import socket
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

DEFAULT_PORTS = [1387, 2408, 8854, 8319, 903, 4198, 3854, 987, 943, 1701, 894, 908]
TARGET_CLEAN_STOP = 100
MAX_CANDIDATES = 2500
TOP_FOR_CONFIG = 5

def test_endpoint(ip_str, port, timeout=0.8):
    start = time.perf_counter()
    try:
        with socket.create_connection((ip_str, port), timeout=timeout):
            ms = int((time.perf_counter() - start) * 1000)
            return (ms, f"{ip_str}:{port}")
    except OSError:
        return None

def build_candidate_pool():
    pool = []

    # محدوده متمرکز دور و بر 8.6.112.121 (100 تا 160) با تکرار بیشتر برای شانس بالاتر
    near_121 = [f"8.6.112.{i}" for i in range(100, 161)]
    pool.extend(near_121 * 2)

    priority_cidrs = [
        "8.6.112.0/24",
        "162.159.192.0/24",
        "162.159.193.0/24",
        "162.159.195.0/24",
        "162.172.0.0/24",
        "185.229.58.0/24",
        "185.229.59.0/24",
        "185.229.60.0/24",
        "188.114.96.0/24",
        "188.114.97.0/24",
        "188.114.98.0/24",
        "188.114.99.0/24",
    ]
    for cidr in priority_cidrs:
        net = ipaddress.ip_network(cidr, strict=False)
        pool.extend([str(ip) for ip in net.hosts()])

    # اضافه کردن آی‌پی‌های تصادفی از بازه 160 تا 190
    while len(pool) < MAX_CANDIDATES:
        a = random.randint(160, 190)
        b = random.randint(0, 255)
        c = random.randint(0, 255)
        d = random.randint(1, 254)
        ip_str = f"{a}.{b}.{c}.{d}"
        ip_obj = ipaddress.ip_address(ip_str)
        if not (ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_reserved or ip_obj.is_multicast):
            pool.append(ip_str)

    random.shuffle(pool)
    return pool[:MAX_CANDIDATES]

def main():
    print("=== Freenetvt Smart IP Scanner ===")
    print(f"Stop at: {TARGET_CLEAN_STOP} clean IPs | Focus zone: 8.6.112.100-160 + CIDRs + ~160-190")
    candidates = build_candidate_pool()
    tasks = [(ip, random.choice(DEFAULT_PORTS)) for ip in candidates]

    clean = []
    with ThreadPoolExecutor(max_workers=80) as pool:
        futures = [pool.submit(test_endpoint, ip, port) for ip, port in tasks]
        for fut in as_completed(futures):
            if len(clean) >= TARGET_CLEAN_STOP:
                break
            res = fut.result()
            if res:
                ms, ep = res
                clean.append((ms, ep))
                print(f"[OK #{len(clean)}/{TARGET_CLEAN_STOP}] {ep} -> {ms} ms")
                if len(clean) >= TARGET_CLEAN_STOP:
                    print(f"\nReached {TARGET_CLEAN_STOP} clean IPs. Stopping scan!")
                    break

    clean.sort(key=lambda x: x[0])
    if not clean:
        print("\nNo clean IPs responded on this network.")
        return

    top_ips = clean[:TOP_FOR_CONFIG]

    with open("targets.txt", "w", encoding="utf-8") as f:
        for _, ep in top_ips:
            f.write(ep + "\n")

    with open("scanned_ips.txt", "w", encoding="utf-8") as f:
        for ms, ep in clean:
            f.write(f"{ep}  # {ms}ms\n")

    print(f"\nSaved {len(clean)} clean IPs to scanned_ips.txt.")
    print(f"Top {len(top_ips)} fastest IPs saved to targets.txt for config creation:")
    for idx, (ms, ep) in enumerate(top_ips, 1):
        print(f"  {idx}. {ep} ({ms} ms)")

if __name__ == "__main__":
    main()
