import machine
import utime

my_led = machine.Pin('LED', machine.Pin.OUT)

while True:
    my_led.value(1)
    utime.sleep(1)
    my_led.value(0)
    utime.sleep(1)
        
