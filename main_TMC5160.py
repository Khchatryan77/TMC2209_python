from machine import Pin, SPI
import time

# SPI pins
SPI_SCK = Pin(2, Pin.OUT)
SPI_MOSI = Pin(3, Pin.OUT)
SPI_MISO = Pin(4, Pin.IN)
SPI_CS = Pin(5, Pin.OUT)

step_pin = Pin(0, Pin.OUT)
dir_pin = Pin(1, Pin.OUT)
en = Pin(12, Pin.OUT)

dir_pin.value(0)

W = 0x80  # Write command
R = 0x00  # Read command

spi = SPI(0, baudrate=1000000, polarity=0, phase=0,
          sck=SPI_SCK, mosi=SPI_MOSI, miso=SPI_MISO)

# --- Functions ---

def tmc_write(register, value):
    SPI_CS.value(0)  # CS low
    first_byte = W | register
    packet = bytearray([
        first_byte,
        (value >> 24) & 0xFF,
        (value >> 16) & 0xFF,
        (value >> 8) & 0xFF,
        (value & 0xFF)
    ])
    val = int.from_bytes(packet, "big")
    print(hex(val))
    spi.write(packet)
    SPI_CS.value(1)  # CS high

def tmc_read(register):
    SPI_CS.value(0)
    
    first_byte = R | register
    packet = bytearray([first_byte], 0x00000000)
    spi.write(packet)
    response = bytearray(4)
    spi.readinto(response)
    SPI_CS.value(1)
    # Convert 4-byte response to integer
    #return (response[0] << 24) | (response[1] << 16) | (response[2] << 8) | response[3]
    value = int.from_bytes(response, "big")
    return hex(value)

def tmc_init():
    pass
    #tmc_write(0x00, 0x10) # shaft dir

def set_motor_velocity(velocity):
    # Example placeholder: convert velocity to register value
    #tmc_write(VMAX_REGISTER, velocity_value)
    pass

en.value(0)
#tmc_init()

tmc_write(0x00, 0x0010) # shaft dir

tmc_write(0x10, 0x00160808)  #I_HOLD_CURRENT
tmc_write(0x6C, 0x130140C3)  #Chopconf
#tmc_write(0x70, 0x170140C3)  # PWMCONF

tmc_write(0X20, 0X01)  # RAMPMODE

tmc_write(0X23, 10)  # VSTART
tmc_write(0X27, 2000)  # max velocity
tmc_write(0X26, 500)   # acceleration
tmc_write(0X28, 500)   # deccel
tmc_write(0X2B, 500)  # VSTOP

# --- Move motor to target position ---
tmc_write(0X2D, 500)  # move 10,000 steps

while True:
    
    '''
    for i in range(6400):
        step_pin.value(1)        # Set high
        time.sleep_us(450)       # Wait 500 microseconds
        step_pin.value(0)        # Set low
        time.sleep_us(450)       # Optional: delay between steps
    '''
    
    # Example motor commands
    time.sleep(1)
    #tmc_write(0X2D, 1000)  # move 10,000 steps
    #response = tmc_read(0x6C)
    #response = tmc_read(0x00)
    response = tmc_read(0x2D)
    print('response', response)
