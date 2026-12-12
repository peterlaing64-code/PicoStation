import motor
import network
from wifi import ssid
from wifi import password
import urequests as requests
import time
import ntptime
import uasyncio

import dst

#_-----------------------------------
from machine import Pin
from rotary_irq_rp2 import RotaryIRQ
from rotary import Rotary
import machine
my_led = machine.Pin('LED', machine.Pin.OUT)
my_led.value(1)
rotary = RotaryIRQ(14, 15, pull_up=True, min_val=0, max_val=72, range_mode=Rotary.RANGE_BOUNDED)

# Note: the encoder we're using has a built in pull-up on the push button
#  if you're using a plain rotary encoder you might want to enable the
#  built in pull-up on the Pico with:
btn = Pin(12, Pin.IN, Pin.PULL_UP)
current_val = 0  # Track the last known value of the encoder
#-------------------------------------------------
time_motor = motor.FullStepMotor.frompins(19,18,17,16)
rain_motor = motor.FullStepMotor.frompins(0,1,2,3)
humid_motor = motor.FullStepMotor.frompins(4,5,6,7)
wind_motor = motor.FullStepMotor.frompins(8,9,10,11)
temp_motor = motor.FullStepMotor.frompins(28,27,26,22)
#---------------------------------------------------

def connect():
    #Connect to WLAN
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(ssid, password)
    while wlan.isconnected() == False:
        print('Waiting for connection...')
        time.sleep(8)
    ip = wlan.ifconfig()[0]
    print(f'Connected on {ip}')
    # --- Sync time via NTP ---
    try:
        print("Syncing time with NTP...")
        ntptime.settime()  # Sets Pico's RTC (UTC)
        print("Time synced!")
    except:
        pass
    return ip
connect()

# Adjust for your timezone (e.g., UK = UTC+1 in summer)
USR_TIME_OFFSET = -5 * 3600  # Eastern Standard Time (UTC-5)
dst_state = dst.check_dst()
if dst_state == True:
    TIME_OFFSET = USR_TIME_OFFSET + 3600
    print('Daylight savings time is IN EFFECT! :0')
else:
    TIME_OFFSET = USR_TIME_OFFSET
    print('No daylight savings time here :)')
    
#---------------------------------------------------
now = time.time() + TIME_OFFSET
local_time = time.localtime(now)
raw_hour = local_time[3]
#---------------------------------------------------
def build_url(base_url, params):
    query = "&".join([f"{key}={value}" for key, value in params.items()])
    return f"{base_url}?{query}"
params = {
    "latitude": 40.4406,
    "longitude": -79.9959,
    "hourly": "temperature_2m,relative_humidity_2m,precipitation_probability,wind_speed_10m",
    "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
    "wind_speed_unit": "kn",
    "temperature_unit": "fahrenheit",
    "precipitation_unit": "inch",
}

#---------------------------------------------------
class temp_gauge:
    def __init__(self):
        pass
    async def set_value(self, value, speed=1):
        value = max(10, min(100, value))
        position = value * 3 - 30
        final_pos = 360 - position

        await temp_motor.step_until_angle(final_pos)

temp_gauge = temp_gauge()
temp_motor.zero()

#---------------------------------------------------
class rain_gauge:
    def __init__(self):
        pass
    async def set_value(self, value, speed=1):
        value = max(0, min(100, value))
        position = value*2
        final_pos = 360 - position
        await rain_motor.step_until_angle(final_pos)
    def disable(self):
        rain_motor.disable_stepper()
rain_gauge = rain_gauge()
rain_motor.zero()

#---------------------------------------------------
class humid_gauge:
    def __init__(self):
        pass
    async def set_value(self, value, speed=1):
        value = max(0, min(100, value))
        position = value*2
        final_pos = 360 - position
        
        await humid_motor.step_until_angle(final_pos)

humid_gauge = humid_gauge()
humid_motor.zero()

#---------------------------------------------------
class wind_gauge:
    def __init__(self):
        pass
    async def set_value(self, value, speed=1):
        value = max(0, min(15, value))
        position = value*12
        final_pos = 360 - position
        await wind_motor.step_until_angle(final_pos)

wind_gauge = wind_gauge()
wind_motor.zero()
#---------------------------------------------------
class time_gauge:
    def __init__(self):
        pass
    async def set_value(self, hour, minute=0, speed=1):
#         position = hour*30
#         final_pos = 360 - position
#         print(final_pos)
#         await time_motor.step_until_angle(final_pos, speed)
        position = hour * 30 + (minute / 60) * 30
        final_pos = 360 - position
        #print(final_pos)
        await time_motor.step_until_angle(final_pos)

time_gauge = time_gauge()
time_motor.zero()
#---------------------------------------------------

async def poll_encoder():
    global current_val
    while True:
        if btn.value() == 0:  # Has the button been pressed?
            print("Reset encoder to:", 0)
            rotary.reset()
            await uasyncio.sleep_ms(350)

        new_val = rotary.value()
        if current_val != new_val:
            print('Encoder value:', new_val)
            my_led.value(1)
            await uasyncio.sleep_ms(15)
            my_led.value(0)
            current_val = new_val

        await uasyncio.sleep_ms(20)
#---------------------------------------------------
async def update_gauges(api_response, hour, minute):
    cur_chance_rain = api_response['hourly'].get('precipitation_probability')[raw_hour]
    await uasyncio.gather(
        temp_gauge.set_value(api_response['current'].get('temperature_2m')),
        rain_gauge.set_value(cur_chance_rain),
        humid_gauge.set_value(api_response['current'].get('relative_humidity_2m')),
        wind_gauge.set_value(api_response['current'].get('wind_speed_10m')),
        time_gauge.set_value(hour, minute=0),
    )
    rain_gauge.disable()
#---------------------------------------------------
async def update_gauges_future(api_response, hour, minute, current_val):
    fut_chance_rain = api_response['hourly'].get('precipitation_probability')[current_val + raw_hour]
    print(api_response['hourly'].get('temperature_2m')[current_val + raw_hour])
    await uasyncio.gather(
        temp_gauge.set_value(api_response['hourly'].get('temperature_2m')[current_val + raw_hour], speed=2),
        rain_gauge.set_value(fut_chance_rain),
        humid_gauge.set_value(api_response['hourly'].get('relative_humidity_2m')[current_val + raw_hour], speed=2),
        wind_gauge.set_value(api_response['hourly'].get('wind_speed_10m')[current_val + raw_hour], speed=2),
        time_gauge.set_value((current_val + hour) % 12, minute=0, speed=2),
    )
    rain_gauge.disable()
#---------------------------------------------------  
api_cache = None
#---------------------------------------------------
async def weather_loop():
    global api_cache
    while True:
        print("Fetching weather data...")
        url = build_url("https://api.open-meteo.com/v1/forecast", params)
        api_response_raw = requests.get(url)
        api_cache = api_response_raw.json()
        print(api_cache)
        api_response_raw.close()
        #------------------------------------------------
        print("Current Temp:", api_cache['current'].get('temperature_2m'))
        print("Current Humidity:", api_cache['current'].get('relative_humidity_2m'))
        print("Current Wind:", api_cache['current'].get('wind_speed_10m'))
        print("Current Chance Of Rain:", api_cache['hourly'].get('precipitation_probability')[0])
        #-------------------------------------------------
        await uasyncio.sleep(60)
#---------------------------------------------------
async def gauge_loop():
    global raw_hour
    while True:
        if api_cache is not None:
            now = time.time() + TIME_OFFSET
            local_time = time.localtime(now)
            raw_hour = local_time[3]
            hour = raw_hour % 12
            minute = local_time[4]
            print(local_time)
            
            if current_val == 0:
                await update_gauges(api_cache, hour, minute)
            else:
                await update_gauges_future(api_cache, hour, minute, current_val)

        await uasyncio.sleep(1)
#---------------------------------------------------
async def main():
    uasyncio.create_task(poll_encoder())
    uasyncio.create_task(weather_loop())
    await gauge_loop()
#---------------------------------------------------
uasyncio.run(main())
#--------------------------------------------------- 


