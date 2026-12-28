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
        self.WLANSTA.active(True)
        await asyncio.sleep(1)
        available = {ap[0].decode() for ap in self.WLANSTA.scan()}
        print("Visible networks:", available)
        for i in range(len(self.SSIDLIST)):
            SSID = self.SSIDLIST[i]
            PASSWORD = self.PASSWORDLIST[i]
            if SSID not in available:
                print(f"Skipping {SSID} (not in range)")
                continue
            if self.WLANSTA.isconnected():
                return self.WLANSTA
            try:
                self.WLANSTA.disconnect()
            except OSError:
                pass
            await asyncio.sleep(0.5)
            self.WLANSTA.connect(SSID, PASSWORD)
            for _ in range(10):
                await asyncio.sleep(1)
                if self.WLANSTA.isconnected():
                    print(f"Connected to {SSID} successfully!")
                    return self.WLANSTA
                status = self.WLANSTA.status()
                if status in (network.STAT_WRONG_PASSWORD, network.STAT_NO_AP_FOUND, network.STAT_CONNECT_FAIL):
                    print(f"Failed to connect to {SSID} because {status}")
                    break
            else:
                print(f"Failed to connect to {SSID} because timeout")
            try:
                self.WLANSTA.disconnect()
            except OSError:
                pass
            await asyncio.sleep(0.5)
        if not self.WLANSTA.isconnected():
            print("AP")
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
            gc.collect()
            RAW = requests.get(f"http://{self.server}/external/api/get?token={self.token}&v4&v6")
            try:
                Returned = RAW.json 
            except ValueError:
                Returned = None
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
            gc.collect()
            RAW = requests.get(f"http://{self.server}/external/api/batch/update?token={self.token}&v0={Value.get('PM2.5')}&v1={Value.get('PM10')}&v2={Value.get('AQI')}&v6={Value.get('HEALTH')}&v7={Value.get('STATUS')}")
            return (RAW.status_code, RAW.text)
        except OSError as err:
            print(f"Blynk: {err}")
        finally:
            if RAW is not None:
                RAW.close()

    def CheckConnection(self):
        return self.WLANSTA.isconnected()