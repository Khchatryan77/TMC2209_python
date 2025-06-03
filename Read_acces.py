from machine import UART, Pin
import time

# UART1 on GPIO8 (TX) and GPIO9 (RX)
uart = UART(1, baudrate=115200, tx=Pin(8), rx=Pin(9))  # 115200 is more typical

# def crc8(data):
#     crc = 0
#     for byte in data:
#         crc ^= byte
#         for _ in range(8):
#             if crc & 0x80:
#                 crc = (crc << 1) ^ 0x07
#             else:
#                 crc <<= 1
#             crc &= 0xFF
#     return crc

def crc8(data: bytes, poly: int = 0x07, init_crc: int = 0x00) -> int:
    crc = init_crc
    for byte in data:
        for _ in range(8):
            if (crc & 0x80) ^ (byte & 0x01):   #MSB
                crc = (crc << 1) ^ poly
            else:
                crc <<= 1
            crc &= 0xFF
            byte = byte >> 1
    time.sleep_us(500)
    return crc

SLAVE_ADDR = 0x00
GCONF = 0x00
IFCNT = 0x02

def write_register(slave, reg, value):
    sync = 0x55
    addr = slave
    reg_write = reg | 0x80
    data = [(value >> 24) & 0xFF,
            (value >> 16) & 0xFF,
            (value >> 8) & 0xFF,
            value & 0xFF]
    packet = [sync, addr, reg_write] + data
    crc = crc8(packet)
    uart.write(bytearray(packet + [crc]))
    print("Sent write:", [hex(b) for b in packet + [crc]])
    time.sleep_ms(10)

def read_register(slave, reg):
    sync = 0x05
    addr = slave
    packet = [sync, addr, reg]
    crc = crc8(packet)
    uart.write(bytearray(packet + [crc]))
    print("Sent read:", [hex(b) for b in packet + [crc]])
    time.sleep_ms(10)
    if uart.any():
        response = uart.read(8)
        if response:
            print("Response:", [hex(b) for b in response])
            return response
        else:
            print("No valid data received")
            return None
    else:
        print("UART buffer empty")
        return None

# Example: Write to GCONF to disable PDN and enable UART
write_register(SLAVE_ADDR, GCONF, 0x00000002)  # PDN_DISABLE = 1

# Read IFCNT repeatedly
while True:
    read_register(SLAVE_ADDR, IFCNT)
    time.sleep_ms(1)
