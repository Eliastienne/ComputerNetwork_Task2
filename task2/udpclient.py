import socket
import struct
import time
import statistics
import sys
from datetime import datetime
import pandas as pd

# =========================
# Command Line Arguments
# =========================

if len(sys.argv) != 3:

    print(
        "Usage:\n"
        "python3 udpclient.py "
        "<serverIP> "
        "<serverPort>"
    )

    exit()

HOST = sys.argv[1]
PORT = int(sys.argv[2])

# =========================
# Student Information
# =========================

REAL_ID = 2418
STUDENT_ID = REAL_ID ^ 0x5A3C

# =========================
# Protocol Parameters
# =========================

PACKET_COUNT = 30
WINDOW_SIZE = 5
PAYLOAD_SIZE = 80

# =========================
# Socket
# =========================

client = socket.socket(
    socket.AF_INET,
    socket.SOCK_DGRAM
)

client.settimeout(0.3)

# =========================
# Log File
# =========================

log_file = open(
    "run_log.txt",
    "w",
    encoding="utf-8"
)

# =========================
# Statistics
# =========================

total_send = 0
retransmit_count = 0

# =========================
# Connection Request
# =========================

packet = struct.pack(
    "!HH",
    1,
    STUDENT_ID
)

client.sendto(
    packet,
    (HOST, PORT)
)

data, addr = client.recvfrom(1024)

msg_type = struct.unpack(
    "!H",
    data
)[0]

if msg_type != 2:

    print("Connection Failed")
    exit()

print("Connection Established")

# =========================
# Build Packets
# =========================

packets = {}
packet_range = {}

current_byte = 1

for seq in range(
    1,
    PACKET_COUNT + 1
):

    msg = (
        f"Packet-{seq}"
        .ljust(
            PAYLOAD_SIZE,
            "*"
        )
    ).encode()

    start_byte = current_byte

    end_byte = (
        current_byte
        + len(msg)
        - 1
    )

    packet_range[seq] = (
        start_byte,
        end_byte
    )

    current_byte = (
        end_byte + 1
    )

    packets[seq] = (
        struct.pack(
            "!HHH",
            3,
            seq,
            len(msg)
        )
        + msg
    )

# =========================
# GBN
# =========================

base = 1
next_seq = 1

send_time = {}

rtt_list = []

while base <= PACKET_COUNT:

    while (
        next_seq < base + WINDOW_SIZE
        and next_seq <= PACKET_COUNT
    ):

        client.sendto(
            packets[next_seq],
            (HOST, PORT)
        )

        total_send += 1

        send_time[next_seq] = time.time()

        x, y = packet_range[next_seq]

        print(
            f"第{next_seq}个"
            f"(第{x}~{y}字节)"
            f"client端已经发送"
        )

        log_file.write(
            f"{datetime.now()} "
            f"SEND Seq={next_seq}\n"
        )

        next_seq += 1

    try:

        data, addr = client.recvfrom(
            1024
        )

        ack_type, ack_seq, server_time = struct.unpack(
            "!HHd",
            data
        )

        if ack_type != 4:
            continue

        server_clock = datetime.fromtimestamp(
            server_time
        ).strftime(
            "%H:%M:%S"
        )

        log_file.write(
            f"{datetime.now()} "
            f"ACK={ack_seq}\n"
        )

        for seq in range(
            base,
            ack_seq + 1
        ):

            if seq in send_time:

                rtt = (
                    time.time()
                    - send_time[seq]
                ) * 1000

                x, y = packet_range[seq]

                print(
                    f"第{seq}个"
                    f"(第{x}~{y}字节)"
                    f"server端已经收到，"
                    f"RTT={rtt:.2f} ms，"
                    f"Server Time={server_clock}"
                )

                rtt_list.append(
                    rtt
                )

        base = ack_seq + 1

    except socket.timeout:

        print(
            f"Timeout -> Go Back To {base}"
        )

        log_file.write(
            f"{datetime.now()} "
            f"TIMEOUT base={base}\n"
        )

        for seq in range(
            base,
            next_seq
        ):

            client.sendto(
                packets[seq],
                (HOST, PORT)
            )

            total_send += 1
            retransmit_count += 1

            send_time[seq] = time.time()

            x, y = packet_range[seq]

            print(
                f"重传第{seq}个"
                f"(第{x}~{y}字节)"
                f"数据包"
            )

            log_file.write(
                f"{datetime.now()} "
                f"RETRANSMIT Seq={seq}\n"
            )
# =========================
# Statistics
# =========================

print(
    "\n========== RTT Statistics =========="
)

if len(rtt_list) > 0:

    print(
        f"Packets: {len(rtt_list)}"
    )

    rtt_series = pd.Series(
        rtt_list
    )

    print(
        f"Max RTT: "
        f"{rtt_series.max():.2f} ms"
    )

    print(
        f"Min RTT: "
        f"{rtt_series.min():.2f} ms"
    )

    print(
        f"Average RTT: "
        f"{rtt_series.mean():.2f} ms"
    )

    print(
        f"Std RTT: "
        f"{rtt_series.std():.2f} ms"
    )

# =========================
# Loss Rate
# =========================

loss_rate = (
    1 -
    PACKET_COUNT / total_send
) * 100

print(
    f"Total Send: {total_send}"
)

print(
    f"Retransmissions: "
    f"{retransmit_count}"
)

print(
    f"Loss Rate: "
    f"{loss_rate:.2f}%"
)

log_file.close()

client.close()