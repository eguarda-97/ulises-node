import machine
import dht
import machine

import sys
import network
import ntptime
import requests
import time

from config import wifi_ssid, wifi_pass, post_url, api_key

class Device():
    def __init__(self):
        # self.wdt = machine.WDT(timeout= 5 * 60 * 1000)
        self.rtc = machine.RTC()
        self.dht22 = dht.DHT22(machine.Pin(15))
        self.dht22_temp = 0
        self.dht22_humi = 0
        
        # Turn off power-on LED
        self.pwr_led = machine.Pin(2, machine.Pin.OUT)
        self.pwr_led.on()
        time.sleep(2)
    
    # Main execution
    def main_execution(self):
        self.connect_to_wifi()
        # self.wdt.feed()
        self.sync_time()
        # self.wdt.feed()
        self.dht22_measure()
        self.send_data()
        self.go_to_sleep()
        
    
    # Connect to Wi-Fi
    def connect_to_wifi(self):
        try:
            wlan = network.WLAN(network.STA_IF)
            wlan.active(True)
            if not wlan.isconnected():
                wlan.connect(wifi_ssid, wifi_pass)
                while not wlan.isconnected():
                    machine.idle()
                
                return True
            
        except Exception as e:
            print(sys.print_exception(e))
            return False
        
    # Sync RTC datetime with server
    def sync_time(self):
        retries = 3
        for _ in range(retries):
            try:
                ntptime.settime()
                self.rtc = machine.RTC()
                return True
            
            except Exception:
                time.sleep(1)
        return False
    
    # Measure DHT22 sensor
    def dht22_measure(self):
        try:
            self.dht22.measure()
            self.dht22_temp = self.dht22.temperature()
            self.dht22_humi = self.dht22.humidity()
            return True
        
        except Exception as e:
            print(sys.print_exception(e))
            return False
        
    # Send data to server
    def send_data(self):
        try:
            buffer = {"t": round(self.dht22_temp, 1), "h": round(self.dht22_humi, 1)}
            headers = {
                "Content-Type":  "application/json",
                "User-Agent":    "ESP32-MicroPython",
                "Authorization": "API-Key " + api_key,
                "Connection":    "close"
            }
            resp = requests.post(post_url, headers=headers, json=buffer)
            resp.close()
            return True
        
        except Exception as e:
            print(sys.print_exception(e))
            return False
        
        
    # Go to sleep
    def go_to_sleep(self):
        self.pwr_led.off()
        sleep_time = 620 # 10 minutes + 20 seconds for shift
        machine.deepsleep(sleep_time*1000)
        
