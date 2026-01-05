import socket
import argparse
import threading
from queue import Queue
import time
import logging
from datetime import datetime

print_lock = threading.Lock()
open_ports = []

logging.basicConfig(
    filename="port_scanner.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
output_file = f"scan_results_{timestamp}.txt"

def scan_port(target_ip, port):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        result = sock.connect_ex((target_ip, port))

        if result == 0:
            try:
                service = socket.getservbyport(port)
            except:
                service = "Unknown Service"

            result_text = f"Port {port} OPEN | Service: {service}"

            with print_lock:
                print(f"[+] {result_text}")
                open_ports.append(port)

            with open(output_file, "a") as f:
                f.write(result_text + "\n")

            logging.info(result_text)

        sock.close()

    except Exception as e:
        logging.error(f"Error scanning port {port}: {e}")

def worker():
    while not q.empty():
        port = q.get()
        scan_port(target, port)
        q.task_done()

def print_summary(start_time, end_time, target):
    total_ports = 1024
    open_count = len(open_ports)
    closed_ports = total_ports - open_count
    duration = round(end_time - start_time, 2)

    summary = f"""
==================== SCAN SUMMARY ====================
Target IP           : {target}
Total Ports Scanned : {total_ports}
Open Ports Found    : {open_count}
Closed Ports        : {closed_ports}
Scan Duration       : {duration} seconds
Scan Date & Time    : {datetime.now()}
======================================================
"""
    print(summary)

    with open(output_file, "a") as f:
        f.write(summary)

    logging.info("Scan Summary Generated")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Automated Port Scanner")
    parser.add_argument("target", help="Target IP address to scan")
    parser.add_argument("-t", "--threads", type=int, default=100,
                        help="Number of threads (default: 100)")
    args = parser.parse_args()

    target = args.target
    thread_count = args.threads

    print("\n" + "=" * 60)
    print("AUTOMATED PORT SCANNER")
    print(f"Target IP     : {target}")
    print("Port Range    : 1 - 1024")
    print(f"Threads Used  : {thread_count}")
    print(f"Output File   : {output_file}")
    print("Log File      : port_scanner.log")
    print("=" * 60 + "\n")

    start_time = time.time()

    q = Queue()
    for port in range(1, 1025):
        q.put(port)

    for _ in range(thread_count):
        thread = threading.Thread(target=worker)
        thread.daemon = True
        thread.start()

    q.join()
    end_time = time.time()

    print_summary(start_time, end_time, target)
    print("Scan Completed Successfully ✔")
