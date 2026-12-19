import network
import asyncio
import requests
import json
from controller import wifimgr
class Remote:
    def __init__(self):
        self.load_wifi()
        self.GetCredential()
    def load_wifi(self):
        with open("controller/wifi.json", "r") as f:
            data = json.load(f)
        self.SSIDLIST = data.get("SSID", [])
        self.PASSWORDLIST = data.get("PASSWORD", [])
    async def NetworkConfig(self):
        return await wifimgr.start()
    async def STAConnect(self):
        WLANSTA = network.WLAN(network.WLAN.IF_STA)
        for i in range(len(self.SSIDLIST)):
            SSID = self.SSIDLIST[i]
            PASSWORD = self.PASSWORDLIST[i]
            if WLANSTA.isconnected():
                return WLANSTA
            try:
                WLANSTA.disconnect()
            except OSError:
                pass
            WLANSTA.active(False)
            await asyncio.sleep(0.2)
            WLANSTA.active(True)
            await asyncio.sleep(0.2)
            WLANSTA.connect(f"{SSID}", f"{PASSWORD}")
            while WLANSTA.status() == network.STAT_CONNECTING:
                await asyncio.sleep(2)
            if WLANSTA.status() == network.STAT_GOT_IP:
                print(f"Connect to {SSID} sucessfully!")
                return
        print("Failed to connect to all added network, AP mode is now enabled")
        try:
            WLANSTA.disconnect()
        except OSError:
            pass
        saved = await self.NetworkConfig()
        if saved:
            self.load_wifi()
            return await self.STAConnect()
    def GetCredential(self):
        with open("controller/blynkcredential.json", "r") as f:
            Credential = json.load(f) #type: dict
        self.server = Credential.get("server_address") #type: str
        self.token = Credential.get("token") #type: str
    async def GetData(self, DataStream: int):
        VirtualPin = f"v{DataStream}"
        RAW = None
        try:
            RAW = requests.get(f"https://{self.server}/external/api/get?token={self.token}&{VirtualPin}")
            Returned = RAW.text
            return Returned
        finally:
            if RAW is not None:
                RAW.close()
    async def UpdateData(self, DataStream: int, Value):
        VirtualPin = f"v{DataStream}"
        RAW = None
        try:
            RAW = requests.get(f"https://{self.server}/external/api/update?token={self.token}&{VirtualPin}={Value}")
        finally:
            if RAW is not None:
                RAW.close()