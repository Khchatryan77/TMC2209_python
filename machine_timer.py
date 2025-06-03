from machine import UART, Pin
import time

# # uart = UART(0, baudrate=115200, tx=Pin(0), rx=Pin(1), bits=8, parity=1, stop=2)
uart = UART(1, baudrate=115200, tx=Pin(8), rx=Pin(9))


step_pin = Pin(3, Pin.OUT)
dir_pin = Pin(2, Pin.OUT)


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

IFCNT = 0x00

def read_register(addr, reg):
    sync = 0x05
    rw_bit = 0x80
    # packet = [sync, addr, rw_bit ]
    packet = [sync, addr, rw_bit, 0x20, 0x00, 0x00, 0x00]
    crc = crc8(bytes(packet))
    # crc = calculate_crc(bytes(packet))

    print('crc8', hex(crc))
    uart.write(bytearray(packet + [crc]))
    # uart.write(bytearray(packet + [0x7D]))
    print('uart_send', bytearray(packet + [crc]))
    time.sleep(0.1)

    if uart.any():
        response = uart.read()
        print('response', response)
        if response and len(response) == 8:
            print("Raw response:", [hex(b) for b in response])
            return response
        else:
            print("Invalid response length.")
            return None
    else:
        print("No response.")
        return None


def move_steps(steps, direction, delay_us=100):
    dir_pin.value(direction)  # 0 or 1
    for _ in range(steps):
        step_pin.high()
        time.sleep_us(delay_us)
        step_pin.low()
        time.sleep_us(delay_us)


# print("Starting TMC2209 communication and motor test...")
#
while True:
    # result = read_register(SLAVE_ADDR, IFCNT)
    # time.sleep(0.1)

    # Move motor 200 steps in one direction
    # print("Moving motor forward...")
    # move_steps(14400, direction=1)
    #
    # time.sleep(.5)
    #
    # # Move motor back
    # print("Moving motor backward...")
    # move_steps(14400, direction=0)
    #
    # time.sleep(.5)

    print("Moving motor forward...")
    move_steps(12800, direction=1, delay_us=60)

    # time.sleep(1)

    # Move motor back
    # print("Moving motor backward...")
    # move_steps(14400, direction=0, delay_us=100)

    # time.sleep(1)