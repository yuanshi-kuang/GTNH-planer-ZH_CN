"""Minimal stdlib-only Edge Read-Aloud client for zh-CN narration.

Protocol + Sec-MS-GEC v2 token generation mirror edge-tts 7.3.1, but without
aiohttp.  Used offline to pre-render narration lines for the promo video.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import socket
import ssl
import struct
import sys
import time
import uuid
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import drm_token  # noqa: E402

HOST = "speech.platform.bing.com"
PATH = "/consumer/speech/synthesize/readaloud/edge/v1"
TRUSTED_CLIENT_TOKEN = "6A5AA1D4EAFF4E9FB37E23D68491D6F4"
CHROMIUM_FULL_VERSION = "143.0.3650.75"
CHROMIUM_MAJOR = CHROMIUM_FULL_VERSION.split(".")[0]
SEC_MS_GEC_VERSION = f"2-{CHROMIUM_FULL_VERSION}"
UA = (f"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      f"(KHTML, like Gecko) Chrome/{CHROMIUM_MAJOR}.0.0.0 Safari/537.36 "
      f"Edg/{CHROMIUM_MAJOR}.0.0.0")


def date_str() -> str:
    return time.strftime("%a %b %d %Y %H:%M:%S GMT+0000 (Coordinated Universal Time)",
                         time.gmtime())


class WS:
    def __init__(self, timeout: float = 45.0, extra_headers: dict | None = None):
        self.conn_id = uuid.uuid4().hex
        q = urllib.parse.urlencode({
            "TrustedClientToken": TRUSTED_CLIENT_TOKEN,
            "ConnectionId": self.conn_id,
            "Sec-MS-GEC": drm_token.generate_sec_ms_gec_v2(),
            "Sec-MS-GEC-Version": SEC_MS_GEC_VERSION,
        })
        raw = socket.create_connection((HOST, 443), timeout=timeout)
        ctx = ssl.create_default_context()
        self.sock = ctx.wrap_socket(raw, server_hostname=HOST)
        self.sock.settimeout(timeout)
        key = base64.b64encode(os.urandom(16)).decode()
        headers = {
            "Host": HOST,
            "Upgrade": "websocket",
            "Connection": "Upgrade",
            "Sec-WebSocket-Key": key,
            "Sec-WebSocket-Version": "13",
            "Origin": "chrome-extension://jdiccldimpdaibmpdkjnbmckianbfold",
            "User-Agent": UA,
            "Accept-Encoding": "gzip, deflate, br",
            "Accept-Language": "zh-CN,zh;q=0.9",
            "Pragma": "no-cache",
            "Cache-Control": "no-cache",
            "Cookie": f"muid={drm_token.DRM.generate_muid()};",
        }
        if extra_headers:
            headers.update(extra_headers)
        req = f"GET {PATH}?{q} HTTP/1.1\r\n" + "".join(f"{k}: {v}\r\n" for k, v in headers.items()) + "\r\n"
        self.sock.sendall(req.encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise RuntimeError("handshake closed")
            buf += chunk
        head, _, rest = buf.partition(b"\r\n\r\n")
        status = head.split(b"\r\n")[0].decode("latin-1")
        if " 101" not in status:
            raise RuntimeError(f"handshake failed: {status}\n{head[:600].decode('latin-1')}")
        self._buf = rest

    def _read(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise RuntimeError("socket closed")
            self._buf += chunk
        out, self._buf = self._buf[:n], self._buf[n:]
        return out

    def send(self, payload: bytes, opcode: int = 0x1):
        header = bytearray([0x80 | opcode])
        n = len(payload)
        mask = os.urandom(4)
        if n < 126:
            header.append(0x80 | n)
        elif n < (1 << 16):
            header.append(0x80 | 126)
            header += struct.pack(">H", n)
        else:
            header.append(0x80 | 127)
            header += struct.pack(">Q", n)
        header += mask
        header += bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self.sock.sendall(bytes(header))

    def recv_frame(self):
        b1, b2 = self._read(2)
        fin = b1 & 0x80
        opcode = b1 & 0x0F
        n = b2 & 0x7F
        if n == 126:
            n = struct.unpack(">H", self._read(2))[0]
        elif n == 127:
            n = struct.unpack(">Q", self._read(8))[0]
        if b2 & 0x80:
            key = self._read(4)
            data = bytes(b ^ key[i % 4] for i, b in enumerate(self._read(n)))
        else:
            data = self._read(n)
        return bool(fin), opcode, data

    def recv_message(self):
        parts = []
        while True:
            fin, opcode, data = self.recv_frame()
            if opcode == 0x9:
                self.send(data, 0xA)
                continue
            if opcode == 0xA:
                continue
            if opcode == 0x8:
                return None
            parts.append(data)
            if fin:
                return b"".join(parts)

    def close(self):
        try:
            self.send(b"", 0x8)
        except Exception:
            pass
        try:
            self.sock.close()
        except Exception:
            pass


def synth(text: str, voice: str = "zh-CN-XiaoxiaoNeural", rate: str = "+0%",
          pitch: str = "+0Hz", volume: str = "+0%", retries: int = 3) -> bytes:
    last = None
    for attempt in range(retries):
        try:
            return _synth_once(text, voice, rate, pitch, volume)
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(1.5 * (attempt + 1))
    raise last  # type: ignore[misc]


def _synth_once(text, voice, rate, pitch, volume) -> bytes:
    ws = WS()
    try:
        cfg = {"context": {"synthesis": {"audio": {
            "metadataoptions": {"sentenceBoundaryEnabled": "false",
                                "wordBoundaryEnabled": "false"},
            "outputFormat": "audio-24khz-48kbitrate-mono-mp3"}}}}
        ws.send(("\r\n".join([
            f"X-Timestamp:{date_str()}",
            "Content-Type:application/json; charset=utf-8",
            "Path:speech.config",
            "",
            json.dumps(cfg, separators=(",", ":")),
        ])).encode())

        body = ("<speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis' xml:lang='zh-CN'>"
                f"<voice name='{voice}'><prosody pitch='{pitch}' rate='{rate}' volume='{volume}'>"
                f"{text}</prosody></voice></speak>")
        ws.send(("\r\n".join([
            f"X-RequestId:{uuid.uuid4().hex}",
            "Content-Type:application/ssml+xml",
            f"X-Timestamp:{date_str()}Z",
            "Path:ssml",
            "",
            body,
        ])).encode())

        audio = bytearray()
        while True:
            msg = ws.recv_message()
            if msg is None:
                break
            if msg[:1] == b"X":  # text frame: headers end with a blank line
                head, _, payload = msg.partition(b"\r\n\r\n")
            else:  # binary frame: 2-byte big-endian header length prefix
                hlen = int.from_bytes(msg[:2], "big")
                head = msg[2:2 + hlen]
                payload = msg[2 + hlen:]
            flat = head.replace(b"\r\n", b" ")
            if b"Path:turn.end" in flat:
                break
            if b"Path:audio" in flat:
                audio += payload
        if not audio:
            raise RuntimeError("no audio returned")
        return bytes(audio)
    finally:
        ws.close()


if __name__ == "__main__":
    line = "在 GTNH 里搭产线，你还在拿计算器一格格硬算吗？"
    data = synth(line)
    out = Path("work/tts_test.mp3")
    out.write_bytes(data)
    print("mp3 bytes", len(data), "->", out)
