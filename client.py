# This program was modified by Steven Hamm / N00678493

import socket
import argparse
import os
import struct
import time

CHUNK_SIZE = 4096
TIMEOUT = 0.5


def run_client(target_ip, target_port, input_file, window_size):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(TIMEOUT)
    server_addr = (target_ip, target_port)

    if not os.path.exists(input_file):
        print(f"[!] File not found: {input_file}")
        return

    print(f"[*] Sending '{input_file}' to {target_ip}:{target_port}")

    # Read file and build packets
    packets = []
    seq = 0
    with open(input_file, "rb") as f:
        while True:
            data = f.read(CHUNK_SIZE)
            if not data:
                break
            packets.append(struct.pack("!I", seq) + data)
            seq += 1

    # EOF packet
    packets.append(struct.pack("!I", seq))
    total_packets = len(packets)

    base = 0
    next_seq = 0

    while base < total_packets:
        # Send packets within window
        while next_seq < total_packets and next_seq < base + window_size:
            sock.sendto(packets[next_seq], server_addr)
            print(f"[*] Sent packet {next_seq}")
            next_seq += 1

        try:
            ack, _ = sock.recvfrom(4096 + 4)
            if ack.startswith(b"ACK"):
                ack_seq = int(ack[3:].decode())
                print(f"[DEBUG] ACK {ack_seq} received")

                if ack_seq >= base:
                    base = ack_seq + 1
        except socket.timeout:
            print(f"[!] Timeout → Go-Back-N retransmit from {base}")
            next_seq = base

        time.sleep(0.001)  # Small delay to prevent overwhelming the network
    print("[*] File transmission complete")
    sock.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Go-Back-N UDP Client")
    parser.add_argument("--target_ip", default="127.0.0.1")
    parser.add_argument("--target_port", type=int, required=True)
    parser.add_argument("--file", required=True)
    parser.add_argument("--window", type=int, default=5)
    args = parser.parse_args()

    run_client(
        args.target_ip,
        args.target_port,
        args.file,
        args.window
    )
