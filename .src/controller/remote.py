import network
import asyncio
import requests
import json
import gc
from controller import wifimgr
class Remote:
    def __init__(self):
        self.load_wifi()
        self.GetCredential()
        self.WLANSTA = network.WLAN(network.WLAN.IF_STA)
    def load_wifi(self):
        with open("controller/wifi.json", "r") as f:
            data = json.load(f)
        self.SSIDLIST = data.get("SSID", [])
        self.PASSWORDLIST = data.get("PASSWORD", [])
    async def NetworkConfig(self):
        return await wifimgr.start()
    async def STAConnect(self):
        for i in range(len(self.SSIDLIST)):
            SSID = self.SSIDLIST[i]
            PASSWORD = self.PASSWORDLIST[i]
            WLANSTA = self.WLANSTA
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
    async def GetData(self):
        RAW = None
        try:
            gc.mem_free()
            RAW = requests.get(f"http://{self.server}/external/api/get?token={self.token}&v3")
            Returned = (RAW.text, RAW.status_code)
            return Returned
        except OSError as err:
            print(err)
            return (None, None)
        finally:
            if RAW is not None:
                RAW.close()
    async def UpdateData(self,Value: dict):
        RAW = None
        try:
            gc.mem_free()
            RAW = requests.get(f"http://{self.server}/external/api/batch/update?token={self.token}&v0={Value.get('PM2.5')}&v1={Value.get('PM10')}&v2={Value.get('AQI')}&v4={Value.get('HEALTH')}&v5={Value.get('STATUS')}")
            return RAW.status_code
        except OSError as err:
            print(f"Blynk: {err}")
        finally:
            if RAW is not None:
                RAW.close()
    def CheckConnection(self):
        return self.WLANSTA.isconnected()