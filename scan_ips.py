import ipaddress
import random
import socket
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

DEFAULT_CIDRS = [
    "162.159.192.0/24",
    "162.159.193.0/24",
    "162.159.195.0/24",
    "188.114.96.0/24",
    "188.114.97.0/24",
    "188.114.98.0/24",
    "188.114.99.0/24",
]
DEFAULT_PORTS = [2408, 1701, 894, 908]

def test_endpoint(ip_str, port, timeout=1.2):
    start = time.perf_counter()
    try:
        with socket.create_connection((ip_str, port), timeout=timeout):
            ms = int((time.perf_counter() - start) * 1000)
            return (ms, f"{ip_str}:{port}")
    except OSError:
        return None

def main():
    print("=== Freenetvt IP Scanner ===")
    custom = input("Enter CIDR range (or press Enter for default ranges): ").strip()
    cidrs = [custom] if custom else DEFAULT_CIDRS

    all_ips = []
    for cidr in cidrs:
        try:
            net = ipaddress.ip_network(cidr, strict=False)
            all_ips.extend([str(ip) for ip in net.hosts()])
        except ValueError:
            print(f"Invalid CIDR skipped: {cidr}")

    random.shuffle(all_ips)
    sample_ips = all_ips[:150]
    tasks = [(ip, random.choice(DEFAULT_PORTS)) for ip in sample_ips]

    print(f"Scanning {len(tasks)} endpoints... Please wait.\n")
    clean = []
    with ThreadPoolExecutor(max_workers=40) as pool:
        futures = [pool.submit(test_endpoint, ip, port) for ip, port in tasks]
        for fut in as_completed(futures):
            res = fut.result()
            if res:
                ms, ep = res
                clean.append((ms, ep))
                print(f"[OK] {ep} -> {ms} ms")

    clean.sort(key=lambda x: x[0])
    if not clean:
        print("\nNo clean IPs responded on this network.")
        return

    with open("targets.txt", "w", encoding="utf-8") as f:
        for _, ep in clean:
            f.write(ep + "\n")

    with open("scanned_ips.txt", "w", encoding="utf-8") as f:
        for ms, ep in clean:
            f.write(f"{ep}  # {ms}ms\n")

    print(f"\nDone! Saved {len(clean)} clean IPs to targets.txt and scanned_ips.txt")
    print("Top 5 fastest IPs for manual replacement:")
    for ms, ep in clean[:5]:
        print(f"  -> {ep} ({ms} ms)")

if __name__ == "__main__":
    main()
