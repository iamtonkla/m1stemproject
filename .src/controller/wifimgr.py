# MIT License
#
# Copyright (c) 2017 Tayfun ULU
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

import asyncio
import json
import network
import socket
import ure

ap_ssid = "AirPurifier-Setup"
ap_password = "setuppassword"
ap_authmode = 3  # WPA2

NETWORK_PROFILES = "controller/wifi.json"

wlan_ap = network.WLAN(network.AP_IF)
wlan_sta = network.WLAN(network.STA_IF)

server_socket = None


def read_profiles():
    with open(NETWORK_PROFILES, "r") as f:
        data = json.load(f)
    ssids = data.get("SSID", [])
    passwords = data.get("PASSWORD", [])
    profiles = {}
    for i in range(min(len(ssids), len(passwords))):
        profiles[ssids[i]] = passwords[i]
    return profiles


def write_profiles(profiles):
    data = {
        "SSID": list(profiles.keys()),
        "PASSWORD": list(profiles.values()),
    }
    with open(NETWORK_PROFILES, "w") as f:
        json.dump(data, f)


async def do_connect(ssid, password):
    wlan_sta.active(True)
    if wlan_sta.isconnected():
        return True
    print("Trying to connect to %s..." % ssid)
    wlan_sta.connect(ssid, password)
    connected = False
    for _ in range(200):
        connected = wlan_sta.isconnected()
        if connected:
            break
        await asyncio.sleep(0.1)
        print(".", end="")
    if connected:
        print("\nConnected. Network config: ", wlan_sta.ifconfig())
    else:
        print("\nFailed. Not Connected to: " + ssid)
    return connected


def send_header(client, status_code=200, content_length=None):
    client.sendall("HTTP/1.0 {} OK\r\n".format(status_code))
    client.sendall("Content-Type: text/html\r\n")
    if content_length is not None:
        client.sendall("Content-Length: {}\r\n".format(content_length))
    client.sendall("\r\n")


def send_response(client, payload, status_code=200):
    content_length = len(payload)
    send_header(client, status_code, content_length)
    if content_length > 0:
        client.sendall(payload)
    client.close()


def handle_root(client):
    wlan_sta.active(True)
    ssids = sorted(ssid.decode("utf-8") for ssid, *_ in wlan_sta.scan())
    send_header(client)
    client.sendall("""\
        <html>
            <h1 style="color: #5e9ca0; text-align: center;">
                <span style="color: #ff0000;">
                    Wi-Fi Client Setup
                </span>
            </h1>
            <form action="configure" method="post">
                <table style="margin-left: auto; margin-right: auto;">
                    <tbody>
    """)
    while len(ssids):
        ssid = ssids.pop(0)
        client.sendall(
            """\
                        <tr>
                            <td colspan="2">
                                <input type="radio" name="ssid" value="{0}" />{0}
                            </td>
                        </tr>
            """.format(ssid)
        )
    client.sendall(
        """\
                        <tr>
                            <td>Password:</td>
                            <td><input name="password" type="password" /></td>
                        </tr>
                    </tbody>
                </table>
                <p style="text-align: center;">
                    <input type="submit" value="Submit" />
                </p>
            </form>
            <p>&nbsp;</p>
            <hr />
            <h5>
                <span style="color: #ff0000;">
                    Your ssid and password information will be saved into the
                    "%(filename)s" file in your ESP module for future usage.
                    Be careful about security!
                </span>
            </h5>
            <hr />
            <ul>
                <li>
                    Original code from <a href="https://github.com/cpopp/MicroPythonSamples"
                        target="_blank" rel="noopener">cpopp/MicroPythonSamples</a>.
                </li>
                <li>
                    Based on <a href="https://github.com/tayfunulu/WiFiManager"
                        target="_blank" rel="noopener">tayfunulu/WiFiManager</a>.
                </li>
            </ul>
        </html>
        """
        % dict(filename=NETWORK_PROFILES)
    )
    client.close()


def url_decode(text):
    return (
        text.replace("+", " ")
        .replace("%20", " ")
        .replace("%3F", "?")
        .replace("%21", "!")
    )


async def handle_configure(client, request):
    body = request.split("\r\n\r\n", 1)[-1].strip()
    params = {}
    for pair in body.split("&"):
        if "=" in pair:
            key, value = pair.split("=", 1)
            params[key] = url_decode(value)

    ssid = params.get("ssid", "")
    password = params.get("password", "")
    print("Parsed SSID:", repr(ssid), "Password:", repr(password))

    if len(ssid) == 0:
        send_response(client, "SSID must be provided", status_code=400)
        return False

    try:
        profiles = read_profiles()
    except OSError:
        profiles = {}

    profiles[ssid] = password
    write_profiles(profiles)
    print("Saved profile:", repr(ssid), "with pass:", repr(password))

    response = (
        """\
            <html>
                <center>
                    <br><br>
                    <h1 style="color: #5e9ca0; text-align: center;">
                        <span style="color: #ff0000;">
                            Saved WiFi network %(ssid)s. Connecting now...
                        </span>
                    </h1>
                    <br><br>
                </center>
            </html>
        """
        % dict(ssid=ssid)
    )
    send_response(client, response)
    await asyncio.sleep(1)
    wlan_ap.active(False)
    return True


def handle_not_found(client, url):
    send_response(client, "Path not found: {}".format(url), status_code=404)


def stop():
    global server_socket

    if server_socket:
        server_socket.close()
        server_socket = None


async def start(port=80):
    global server_socket

    addr = socket.getaddrinfo("0.0.0.0", port)[0][-1]

    stop()

    wlan_sta.active(True)
    wlan_ap.active(True)
    wlan_ap.config(essid=ap_ssid, password=ap_password, authmode=ap_authmode)

    server_socket = socket.socket()
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind(addr)
    server_socket.listen(1)
    server_socket.setblocking(False)

    print(
        "Connect to WiFi ssid " + ap_ssid + ", default password: " + ap_password
    )
    print("and access the ESP via your favorite web browser at 192.168.4.1.")
    print("Listening on:", addr)

    while True:
        if wlan_sta.isconnected():
            wlan_ap.active(False)
            stop()
            return True

        try:
            client, addr = server_socket.accept()
        except OSError:
            await asyncio.sleep(0.1)
            continue

        print("client connected from", addr)
        try:
            client.settimeout(5.0)

            request = b""
            headers = b""
            body = b""
            try:
                while b"\r\n\r\n" not in request:
                    chunk = client.recv(512)
                    if not chunk:
                        break
                    request += chunk

                headers, _, body = request.partition(b"\r\n\r\n")
                match_len = ure.search(rb"Content-Length:\s*(\d+)", headers)
                if match_len:
                    content_length = int(match_len.group(1))
                    while len(body) < content_length:
                        chunk = client.recv(content_length - len(body))
                        if not chunk:
                            break
                        body += chunk
            except OSError:
                pass

            req_str = (headers + b"\r\n\r\n" + body).decode("utf-8", "ignore")
            print("Request is: {}".format(req_str))
            if "HTTP" not in req_str:
                continue

            url_match = ure.search(r"(?:GET|POST) /(.*?)(?:\?.*?)? HTTP", req_str)
            if url_match is None:
                continue
            url = url_match.group(1).rstrip("/")
            print("URL is {}".format(url))

            if url == "":
                handle_root(client)
            elif url == "configure":
                connected = await handle_configure(client, req_str)
                if connected:
                    stop()
                    return True
            else:
                handle_not_found(client, url)
        except OSError as e:
            print("Client error:", e)
        finally:
            client.close()
