#!/usr/bin/env python3

import board
import busio
import adafruit_ssd1306
import digitalio
import psutil
import time
import socket
from datetime import datetime
from gpiozero import CPUTemperature
from psutil._common import bytes2human
from PIL import Image, ImageDraw, ImageFont

# Screen transition and refresh
Transition = 5
Refresh = 1

######################### init display ##############################################
reset_pin = digitalio.DigitalInOut(board.D4) 
WIDTH = 128
HEIGHT = 64
BORDER = 5
i2c = board.I2C()
oled = adafruit_ssd1306.SSD1306_I2C(WIDTH, HEIGHT, i2c, addr=0x3C, reset=reset_pin)

oled.fill(0)
oled.show()
######################################################################################

#################### Create blank image for drawing ##################################
image = Image.new("1", (oled.width, oled.height))
draw = ImageDraw.Draw(image)
fontsize = 15
font = ImageFont.truetype("arial.ttf", fontsize)
fontb = ImageFont.truetype("arialbold.ttf", fontsize)
#######################################################################################

# Helper function to replace font.getsize() in Pillow 10+
def get_text_size(font, text):
    bbox = font.getbbox(text)
    width = bbox[2] - bbox[0]
    height = bbox[3] - bbox[1]
    return width, height

#########################################################################################################
while True:    
    # Time
    for _ in range(Transition):
        draw.rectangle((0, 0, oled.width, oled.height), outline=0, fill=0)
        text = 'Time'
        current_time = datetime.now().strftime("%H:%M:%S")
        
        font_width, font_height = get_text_size(fontb, text)
        draw.text((oled.width//2 - font_width//2, 0), text, font=fontb, fill=255)

        font_width, font_height = get_text_size(font, current_time)
        draw.text((oled.width//2 - font_width//2, oled.height//2 - font_height//2), current_time, font=font, fill=255)

        oled.image(image)
        oled.show()
        time.sleep(Refresh)

    # CPU
    for _ in range(Transition):
        cpu = str(psutil.cpu_percent()) + '%'
        temp = str(int(CPUTemperature().temperature)) + '°C'

        # Convert load to percentage of CPU cores
        cpu_count = psutil.cpu_count()
        load_avg = psutil.getloadavg()[0]  # 1-minute load
        load_pct = round((load_avg / cpu_count) * 100, 1)  # e.g., 0-100%
        LA = f"{load_pct}%"

        draw.rectangle((0, 0, oled.width, oled.height), outline=0, fill=0)
        title = 'CPU'
        font_width, font_height = get_text_size(fontb, title)
        draw.text((oled.width//2 - font_width//2, 0), title, font=fontb, fill=255)

        draw.text((0, fontsize), 'Usage: ' + cpu, font=font, fill=255)
        draw.text((0, fontsize*2), 'Temp:  ' + temp, font=font, fill=255)
        draw.text((0, fontsize*3), 'Load: ' + LA, font=font, fill=255)

        oled.image(image)
        oled.show()
        time.sleep(Refresh)

    # RAM
    for _ in range(Transition):
        ramUsed = bytes2human(psutil.virtual_memory()[3])
        ramFree = bytes2human(psutil.virtual_memory()[4])
        rampct = str(psutil.virtual_memory()[2])

        draw.rectangle((0, 0, oled.width, oled.height), outline=0, fill=0)
        title = 'RAM'
        font_width, font_height = get_text_size(fontb, title)
        draw.text((oled.width//2 - font_width//2, 0), title, font=fontb, fill=255)

        draw.text((0, fontsize), 'Used: ' + ramUsed, font=font, fill=255)
        draw.text((0, fontsize*2), 'Free: ' + ramFree, font=font, fill=255)
        draw.text((0, fontsize*3), 'Used: ' + rampct + '%', font=font, fill=255)

        oled.image(image)
        oled.show()
        time.sleep(Refresh)

    # SD Card
    for _ in range(Transition):
        sdUsed = bytes2human(psutil.disk_usage('/')[1])
        sdFree = bytes2human(psutil.disk_usage('/')[2])
        sdpct = str(psutil.disk_usage('/')[3])

        draw.rectangle((0, 0, oled.width, oled.height), outline=0, fill=0)
        title = 'SD Card'
        font_width, font_height = get_text_size(fontb, title)
        draw.text((oled.width//2 - font_width//2, 0), title, font=fontb, fill=255)

        draw.text((0, fontsize), 'Used: ' + sdUsed, font=font, fill=255)
        draw.text((0, fontsize*2), 'Free: ' + sdFree, font=font, fill=255)
        draw.text((0, fontsize*3), 'Used: ' + sdpct + '%', font=font, fill=255)

        oled.image(image)
        oled.show()
        time.sleep(Refresh)

    # System info
    for _ in range(Transition):
        draw.rectangle((0, 0, oled.width, oled.height), outline=0, fill=0)
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 1))
        IPAddress = s.getsockname()[0]

        title = 'System info'
        font_width, font_height = get_text_size(fontb, title)
        draw.text((oled.width//2 - font_width//2, 0), title, font=fontb, fill=255)

        draw.text((0, fontsize*2), 'IP: ' + IPAddress, font=font, fill=255)

        oled.image(image)
        oled.show()
        time.sleep(Refresh)
