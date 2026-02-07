# This program was modified by Steven Hamm / N00678493
import socket
import argparse
import struct

CHUNK_SIZE = 4096

def run_server(port, output_file):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("", port))
    print(f"[*] Server listening on port {port}")

    expected_seq = 0
    buffer = {}  # Store out-of-order packets
    f = open(output_file, "wb")

    while True:
        packet, addr = sock.recvfrom(CHUNK_SIZE + 4)
        seq_num = struct.unpack("!I", packet[:4])[0]
        data = packet[4:]

        # EOF packet (len(data) == 0)
        if len(data) == 0:
            if seq_num == expected_seq:
                sock.sendto(f"ACK{seq_num}".encode(), addr)
                print("[*] EOF received")
                break
            else:
                # Still missing packets, send last ACK
                sock.sendto(f"ACK{expected_seq - 1}".encode(), addr)
                continue

        if seq_num == expected_seq:
            # In-order packet: write immediately
            f.write(data)
            expected_seq += 1
            # Check buffer for next in-order packets
            while expected_seq in buffer:
                f.write(buffer.pop(expected_seq))
                expected_seq += 1
            sock.sendto(f"ACK{expected_seq - 1}".encode(), addr)
        elif seq_num > expected_seq:
            # Out-of-order packet: buffer it
            buffer[seq_num] = data
            sock.sendto(f"ACK{expected_seq - 1}".encode(), addr)
        else:
            # Duplicate / old packet: just ACK last in-order
            sock.sendto(f"ACK{expected_seq - 1}".encode(), addr)

    f.close()
    sock.close()
    print("[*] File received successfully")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="UDP Go-Back-N Server")
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    run_server(args.port, args.output)
