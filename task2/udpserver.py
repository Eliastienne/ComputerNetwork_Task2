import socket
import struct
import random
import time

HOST = "0.0.0.0"
PORT = 9999

LOSS_RATE = 0.2

server = socket.socket(
    socket.AF_INET,
    socket.SOCK_DGRAM
)

server.bind(
    (HOST, PORT)
)

print(
    "UDP Server Start"
)

while True:

    # =========================
    # Connection Request
    # =========================

    data, addr = server.recvfrom(
        1024
    )

    msg_type, student_id = struct.unpack(
        "!HH",
        data
    )

    real_id = (
        student_id
        ^ 0x5A3C
    )

    if not (
        0 <= real_id <= 9999
    ):
        continue

    packet = struct.pack(
        "!H",
        2
    )

    server.sendto(
        packet,
        addr
    )

    print(
        "Connection Established"
    )

    # =========================
    # GBN
    # =========================

    expected_seq = 1

    while expected_seq <= 30:

        data, addr = server.recvfrom(
            1024
        )

        msg_type, seq, length = struct.unpack(
            "!HHH",
            data[:6]
        )

        payload = data[
            6:
        ].decode()

        print(
            f"Receive Seq={seq}"
        )

        # =========================
        # Simulate Packet Loss
        # =========================

        if (
            random.random()
            < LOSS_RATE
        ):

            print(
                f"Drop Seq={seq}"
            )

            continue

        # =========================
        # GBN Cumulative ACK
        # =========================

        if seq == expected_seq:

            expected_seq += 1

        server_time = time.time()

        ack = struct.pack(
            "!HHd",
            4,
            expected_seq - 1,
            server_time
        )

        server.sendto(
            ack,
            addr
        )

        print(
            f"Cumulative ACK="
            f"{expected_seq - 1}"
        )

    print(
        "Transmission Finished"
    )