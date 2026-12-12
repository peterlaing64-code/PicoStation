import network
import socket
from time import sleep
my_led = machine.Pin('LED', machine.Pin.OUT)
import machine
import rp2
import sys
from wifi import ssid
from wifi import password
wlan = network.WLAN(network.STA_IF)
def connect():
    #Connect to WLAN
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(ssid, password)
    while wlan.isconnected() == False:
        if rp2.bootsel_button() == 1:
            sys.exit()
        print('Waiting for connection...')
        my_led.value(1)
        sleep(0.5)
        my_led.value(0)
        sleep(0.5)
    ip = wlan.ifconfig()[0]
    print(f'Connected on {ip}')
    return ip



def check_if_connected():
    if wlan.isconnected() == False:
        return False
    elif wlan.isconnected() == True:
        return True

connect()
is_connected = check_if_connected()
print(is_connected)
    
