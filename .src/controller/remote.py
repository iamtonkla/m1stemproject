from micropython import kbd_intr
import network
import asyncio
import urequests
import json

class Remote:
    def __init__(self):
        with open("wifi.json", "r") as f:
            #Note: User should create wifi.json themselves
            data = json.load(f) #type: dict
            self.SSIDLIST = data.get("SSID") #type: list
            self.PASSWORDLIST = data.get("PASSWORD") #type: list
    async def NetworkConfig(self):
        WLANAP= network.WLAN(network.WLAN.IF_AP)
        #Later
    async def STAConnect(self):
        for i in range(len(self.SSIDLIST)):
            WLANSTA = network.WLAN(network.WLAN.IF_STA)
            SSID = self.SSIDLIST[i]
            PASSWORD = self.PASSWORDLIST[i]
            if WLANSTA.isconnected():
                return WLANSTA
            WLANSTA.active(True)
            WLANSTA.connect(f"{SSID}", f"{PASSWORD}")
            while WLANSTA.status() == network.STAT_CONNECTING:
                await asyncio.sleep(2)
            if WLANSTA.status() == network.STAT_GOT_IP:
                print(f"Connect to {SSID} sucessfully!")
                return
        await self.NetworkConfig()