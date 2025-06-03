from machine import UART, Pin
import time

# UART1 on GPIO8 (TX) and GPIO9 (RX)
uart = UART(0, baudrate=115200, tx=Pin(0), rx=Pin(1))  # 115200 is more typical

step_pin = Pin(3, Pin.OUT)
dir_pin = Pin(2, Pin.OUT)

def move_steps(steps, direction, delay_us=100):
    dir_pin.value(direction)  # 0 or 1
    for _ in range(steps):
        step_pin.high()
        time.sleep_us(delay_us)
        step_pin.low()
        time.sleep_us(delay_us)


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
    return crc

def response_uart():
    if uart.any():
    #     R = uart.read()
    #     print('R', R)
        for i in range(10):
            response = uart.read(4)
            if response is not None and len(response) >= 2:
                if response[1] == 255:
                    response2 = uart.read(4)
                    if response2 is not None:
                        print('response', response + response2)
                        print('IFCNT', response2[2])
                    else:
                        pass
                        # print('response2 is None')
                else:
                    pass
                    # print('Its Echo')
            else:
                pass
                # print('response is None or too short')
    else:
        print("Invalid read response:")
    time.sleep_us(50)

def read_register(slave, reg):
    sync = 0x05
    addr = slave
    packet = [sync, addr, reg]
    crc = crc8(packet)
    uart.write(bytearray(packet + [crc]))
    time.sleep_us(70)  #140

    response_uart()

SLAVE_ADDR = 0x00
GCONF = 0x00
IFCNT = 0x02
IOIN = 0x06
TPWMTHRS = 0x22
IHOLD_IRUN = 0x10
CHOPCONF = 0x6C
GSTAT = 0x01
OTP_READ = 0x05
PWMCONF = 0x70

def write_register(slave, reg, value):
    sync = 0x05
    addr = slave
    reg_write = reg | 0x80
    data = [(value >> 24) & 0xFF,
            (value >> 16) & 0xFF,
            (value >> 8) & 0xFF,
            value & 0xFF]

    packet = [sync, addr, reg_write] + data
    crc = crc8(packet)

    uart.write(bytearray(packet + [crc]))
    time.sleep_us(300)

# read_register(SLAVE_ADDR, IOIN)
# read_register(SLAVE_ADDR, OTP_READ)
#
# read_register(SLAVE_ADDR, IFCNT)
# write_register(SLAVE_ADDR, GCONF, 0b00101100)  # PDN_DISABLE = 1
# read_register(SLAVE_ADDR, IFCNT)
#
# write_register(SLAVE_ADDR, IHOLD_IRUN, 0x00020000)
# write_register(SLAVE_ADDR, TPWMTHRS, 0x000504C8)
# #
# write_register(SLAVE_ADDR, PWMCONF, 0x000504C8)
# read_register(SLAVE_ADDR, IFCNT)

while True:
    print("Moving motor forward...")
    move_steps(12800 , direction=0, delay_us=60)
    print("Moving motor forward...")
    move_steps(12800, direction=1, delay_us=60)
