import time
from machine import Pin
from rotary_irq_rp2 import RotaryIRQ
import machine
import utime

my_led = machine.Pin('LED', machine.Pin.OUT)
# Enter the two GPIO pins you connected to data pins A and B
# Note the order of the pins isn't strict, swapping the pins
# will swap the direction of change.
#rotary = RotaryIRQ(14, 15)

# If you're using a Standalone Rotary Encoder instead of a module,
# you might need to enable the internal pull-ups on the Pico
rotary = RotaryIRQ(14, 15, pull_up=True)

# Note: the encoder we're using has a built in pull-up on the push button
#  if you're using a plain rotary encoder you might want to enable the
#  built in pull-up on the Pico with:

btn = Pin(12, Pin.IN, Pin.PULL_UP)

current_val = 0  # Track the last known value of the encoder
while True:
    
    if btn.value() == 0:  # Has the button been pressed?
        print("Reset encoder to:", 0)
        rotary.reset() # Resets the rotary library's internal counter back to zero
        
        time.sleep_ms(350) # A small delay to wait for the button to stop being pressed
        1
        0
    new_val = rotary.value()  # What is the encoder value right now?
    
    if current_val != new_val:  # The encoder value has changed!
        print('Encoder value:', new_val)
        my_led.value(1)
        utime.sleep(0.015)
        my_led.value(0)
        current_val = new_val  # Track this change as the last know value

