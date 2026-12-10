

import sys as _mm_sys


try:
    import re as _mm_re
    if not hasattr(_mm_re, 'S'):
        _mm_16 = 16
    if not hasattr(_mm_re, 'M'):
        _mm_8 = 8
    if not hasattr(_mm_re, 'I'):
        _mm_2 = 2
except Exception:
    pass

try:
    import requests as _mm_requests
    if not getattr(_mm_requests.Session.request, '_mm_compat', False):
        _mm_orig_request = _mm_requests.Session.request

        def _mm_request(self, method, url, *args, **kwargs):
            # Skulpt requests 桥不支持 verify=False，去掉即可
            kwargs.pop('verify', None)
            return _mm_orig_request(self, method, url, *args, **kwargs)

        _mm_request._mm_compat = True
        _mm_requests.Session.request = _mm_request
except Exception:
    pass


def _mm_put_module(name, mod):
    try:
        _mm_sys.modules[name] = mod
    except Exception:
        pass


class bytearray(list):
    def __init__(self, data=None):
        if data is None:
            data = []
        elif isinstance(data, int):
            data = [0] * data
        elif isinstance(data, bytes):
            data = list(data)
        elif isinstance(data, str):
            data = list(data.encode())
        elif isinstance(data, list):
            data = list(data)
        elif isinstance(data, tuple):
            data = list(data)
        elif isinstance(data, bytearray):
            data = list(data)
        list.__init__(self, data)

    @classmethod
    def fromhex(cls, s):
        return cls([int(s[i:i+2], 16) for i in range(0, len(s), 2)])

    def hex(self):
        return ''.join('%02x' % x for x in self)


# ---------------- 纯 Python 摘要（MD5 / SHA256 / HMAC） ----------------
class _MM_MD5(object):
    def __init__(self, data=b''):
        self._buf = bytearray()
        self._n = 0
        self._A = 0x67452301
        self._B = 0xefcdab89
        self._C = 0x98badcfe
        self._D = 0x10325476
        if data:
            self.update(data)

    def update(self, data):
        if isinstance(data, str):
            data = data.encode('utf-8')
        self._buf.extend(data)
        self._n += len(data)
        while len(self._buf) >= 64:
            self._round(bytes(self._buf[:64]))
            del self._buf[:64]

    @staticmethod
    def _rot(v, s):
        v &= 0xffffffff
        return ((v << s) | (v >> (32 - s))) & 0xffffffff

    def _round(self, chunk):
        M = [(chunk[i] | (chunk[i+1] << 8) | (chunk[i+2] << 16) | (chunk[i+3] << 24))
             for i in range(0, 64, 4)]
        K = [0x00000000, 0xd76aa478, 0xe8c7b756, 0x242070db, 0xc1bdceee,
             0xf57c0faf, 0x4787c62a, 0xa8304613, 0xfd469501, 0x698098d8,
             0x8b44f7af, 0xffff5bb1, 0x895cd7be, 0x6b901122, 0xfd987193,
             0xa679438e, 0x49b40821, 0xf61e2562, 0xc040b340, 0x265e5a51,
             0xe9b6c7aa, 0xd62f105d, 0x02441453, 0xd8a1e681, 0xe7d3fbc8,
             0x21e1cde6, 0xc33707d6, 0xf4d50d87, 0x455a14ed, 0xa9e3e905,
             0xfcefa3f8, 0x676f02d9, 0x8d2a4c8a, 0xfffa3942, 0x8771f681,
             0x6d9d6122, 0xfde5380c, 0xa4beea44, 0x4bdecfa9, 0xf6bb4b60,
             0xbebfbc70, 0x289b7ec6, 0xeaa127fa, 0xd4ef3085, 0x04881d05,
             0xd9d4d039, 0xe6db99e5, 0x1fa27cf8, 0xc4ac5665, 0xf4292244,
             0x432aff97, 0xab9423a7, 0xfc93a039, 0x655b59c3, 0x8f0ccc92,
             0xffeff47d, 0x85845dd1, 0x6fa87e4f, 0xfe2ce6e0, 0xa3014314,
             0x4e0811a1, 0xf7537e82, 0xbd3af235, 0x2ad7d2bb, 0xeb86d391]
        A, B, C, D = self._A, self._B, self._C, self._D
        for i in range(64):
            if i < 16:
                F = (B & C) | ((~B & 0xffffffff) & D)
                g = i
                s = [7, 12, 17, 22][i % 4]
            elif i < 32:
                F = (D & B) | ((~D & 0xffffffff) & C)
                g = (5*i + 1) % 16
                s = [5, 9, 14, 20][i % 4]
            elif i < 48:
                F = B ^ C ^ D
                g = (3*i + 5) % 16
                s = [4, 11, 16, 23][i % 4]
            else:
                F = C ^ (B | (~D & 0xffffffff))
                g = (7*i) % 16
                s = [6, 10, 15, 21][i % 4]
            tmp = D
            D = C
            C = B
            B = (B + self._rot((A + F + K[i] + M[g]) & 0xffffffff, s)) & 0xffffffff
            A = tmp
        self._A = (self._A + A) & 0xffffffff
        self._B = (self._B + B) & 0xffffffff
        self._C = (self._C + C) & 0xffffffff
        self._D = (self._D + D) & 0xffffffff

    def hexdigest(self):
        data = bytes(self._buf)
        nbits = (self._n * 8) & 0xffffffffffffffff
        pad = bytearray([0x80])
        pad += bytearray((56 - (len(data) + 1) % 64) % 64)
        pad += nbits.to_bytes(8, 'little')
        tmp = self.__class__(bytes(data) + bytes(pad))

        return ''.join(x[2:] for x in map(
            lambda v: '0x%08x' % v,
            [self._A, self._B, self._C, self._D]))

    def digest(self):
        hx = self.hexdigest()
        return bytes.fromhex(hx)


# ---------------- 真正的 MD5 简化实现 ----------------
def _mm_md5_hex(data):
    if isinstance(data, str):
        data = data.encode('utf-8')
    A0, B0, C0, D0 = 0x67452301, 0xefcdab89, 0x98badcfe, 0x10325476
    msg = bytearray(data)
    nbits = len(data) * 8
    msg.append(0x80)
    while len(msg) % 64 != 56:
        msg.append(0)
    msg += nbits.to_bytes(8, 'little')
    K = [0xd76aa478, 0xe8c7b756, 0x242070db, 0xc1bdceee, 0xf57c0faf, 0x4787c62a, 0xa8304613, 0xfd469501,
         0x698098d8, 0x8b44f7af, 0xffff5bb1, 0x895cd7be, 0x6b901122, 0xfd987193, 0xa679438e, 0x49b40821,
         0xf61e2562, 0xc040b340, 0x265e5a51, 0xe9b6c7aa, 0xd62f105d, 0x2441453, 0xd8a1e681, 0xe7d3fbc8,
         0x21e1cde6, 0xc33707d6, 0xf4d50d87, 0x455a14ed, 0xa9e3e905, 0xfcefa3f8, 0x676f02d9, 0x8d2a4c8a,
         0xfffa3942, 0x8771f681, 0x6d9d6122, 0xfde5380c, 0xa4beea44, 0x4bdecfa9, 0xf6bb4b60, 0xbebfbc70,
         0x289b7ec6, 0xeaa127fa, 0xd4ef3085, 0x4881d05, 0xd9d4d039, 0xe6db99e5, 0x1fa27cf8, 0xc4ac5665,
         0xf4292244, 0x432aff97, 0xab9423a7, 0xfc93a039, 0x655b59c3, 0x8f0ccc92, 0xffeff47d, 0x85845dd1,
         0x6fa87e4f, 0xfe2ce6e0, 0xa3014314, 0x4e0811a1, 0xf7537e82, 0xbd3af235, 0x2ad7d2bb, 0xeb86d391]
    S = ([7, 12, 17, 22] * 4) + ([5, 9, 14, 20] * 4) + ([4, 11, 16, 23] * 4) + ([6, 10, 15, 21] * 4)

    def rot(v, s):
        v &= 0xffffffff
        return ((v << s) | (v >> (32 - s))) & 0xffffffff

    for off in range(0, len(msg), 64):
        ch = msg[off:off+64]
        M = [(ch[i] | (ch[i+1] << 8) | (ch[i+2] << 16) | (ch[i+3] << 24))
             for i in range(0, 64, 4)]
        A, B, C, D = A0, B0, C0, D0
        for i in range(64):
            if i < 16:
                F = (B & C) | ((~B & 0xffffffff) & D)
                g = i
            elif i < 32:
                F = (D & B) | ((~D & 0xffffffff) & C)
                g = (5*i + 1) % 16
            elif i < 48:
                F = B ^ C ^ D
                g = (3*i + 5) % 16
            else:
                F = C ^ (B | (~D & 0xffffffff))
                g = (7*i) % 16
            tmp = D
            D = C
            C = B
            B = (B + rot((A + F + K[i] + M[g]) & 0xffffffff, S[i])) & 0xffffffff
            A = tmp
        A0 = (A0 + A) & 0xffffffff
        B0 = (B0 + B) & 0xffffffff
        C0 = (C0 + C) & 0xffffffff
        D0 = (D0 + D) & 0xffffffff
    return ''.join('%02x' % b for b in (
        [A0 & 0xff, (A0 >> 8) & 0xff, (A0 >> 16) & 0xff, (A0 >> 24) & 0xff,
         B0 & 0xff, (B0 >> 8) & 0xff, (B0 >> 16) & 0xff, (B0 >> 24) & 0xff,
         C0 & 0xff, (C0 >> 8) & 0xff, (C0 >> 16) & 0xff, (C0 >> 24) & 0xff,
         D0 & 0xff, (D0 >> 8) & 0xff, (D0 >> 16) & 0xff, (D0 >> 24) & 0xff]))


# ---------------- 纯 Python SHA256 ----------------
def _mm_sha256_hex(data):
    if isinstance(data, str):
        data = data.encode('utf-8')
    H = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a,
         0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19]
    K = [0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
         0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
         0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
         0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
         0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
         0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
         0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
         0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2]
    msg = bytearray(data)
    nbits = len(data) * 8
    msg.append(0x80)
    while len(msg) % 64 != 56:
        msg.append(0)
    msg += nbits.to_bytes(8, 'big')

    def rot(v, s):
        v &= 0xffffffff
        return ((v >> s) | (v << (32 - s))) & 0xffffffff

    for off in range(0, len(msg), 64):
        w = []
        for i in range(16):
            w.append(int.from_bytes(msg[off+i*4:off+i*4+4], 'big'))
        for i in range(16, 64):
            s0 = rot(w[i-15], 7) ^ rot(w[i-15], 18) ^ (w[i-15] >> 3)
            s1 = rot(w[i-2], 17) ^ rot(w[i-2], 19) ^ (w[i-2] >> 10)
            w.append((w[i-16] + s0 + w[i-7] + s1) & 0xffffffff)
        a, b, c, d, e, f, g, h = H
        for i in range(64):
            S1 = rot(e, 6) ^ rot(e, 11) ^ rot(e, 25)
            ch = (e & f) ^ ((~e & 0xffffffff) & g)
            t1 = (h + S1 + ch + K[i] + w[i]) & 0xffffffff
            S0 = rot(a, 2) ^ rot(a, 13) ^ rot(a, 22)
            mj = (a & b) ^ (a & c) ^ (b & c)
            t2 = (S0 + mj) & 0xffffffff
            h, g, f, e, d, c, b, a = g, f, e, (d + t1) & 0xffffffff, c, b, a, (t1 + t2) & 0xffffffff
        H = [(H[i] + x) & 0xffffffff for i, x in enumerate([a, b, c, d, e, f, g, h])]
    return ''.join('%02x' % b for b in b''.join(x.to_bytes(4, 'big') for x in H))


def _mm_hmac_new(key, msg, digestmod):
    if isinstance(key, str):
        key = key.encode('utf-8')
    if isinstance(msg, str):
        msg = msg.encode('utf-8')
    block = 64
    if len(key) > block:
        if digestmod is _mm_sha256_hex or getattr(digestmod, '__name__', '') == '_mm_sha256_hex':
            key = bytes.fromhex(_mm_sha256_hex(key))
        else:
            key = bytes.fromhex(_mm_md5_hex(key))
    key = key + bytearray(block - len(key))
    o_key = bytes((x ^ 0x5c) for x in key)
    i_key = bytes((x ^ 0x36) for x in key)
    if digestmod is _mm_sha256_hex or getattr(digestmod, '__name__', '') == '_mm_sha256_hex':
        inner = _mm_sha256_hex(i_key + msg)
        outer = _mm_sha256_hex(o_key + bytes.fromhex(inner))
        return type('HMAC', (), {'hexdigest': staticmethod(lambda: outer), 'digest': staticmethod(lambda: bytes.fromhex(outer))})()
    inner = _mm_md5_hex(i_key + msg)
    outer = _mm_md5_hex(o_key + bytes.fromhex(inner))
    return type('HMAC', (), {'hexdigest': staticmethod(lambda: outer), 'digest': staticmethod(lambda: bytes.fromhex(outer))})()


class _MM_HashMod(object):
    def __init__(self, kind):
        self.kind = kind

    def _raw(self, data):
        return _mm_sha256_hex(data) if self.kind == 'sha256' else _mm_md5_hex(data)

    def md5(self, data=b''):
        return type('Digest', (), {'hexdigest': staticmethod(lambda: _mm_md5_hex(data)), 'digest': staticmethod(lambda: bytes.fromhex(_mm_md5_hex(data)))})()

    def sha256(self, data=b''):
        return type('Digest', (), {'hexdigest': staticmethod(lambda: _mm_sha256_hex(data)), 'digest': staticmethod(lambda: bytes.fromhex(_mm_sha256_hex(data)))})()

    def new(self, data=b'', kind=None):
        kind = kind or self.kind
        return self.sha256(data) if kind == 'sha256' else self.md5(data)


try:
    import hashlib
except Exception:
    _mm_hashlib = _MM_HashMod('sha256')
    _mm_hashlib.md5 = lambda data=b'': type('D', (), {'hexdigest': staticmethod(lambda: _mm_md5_hex(data)), 'digest': staticmethod(lambda: bytes.fromhex(_mm_md5_hex(data)))})()
    _mm_hashlib.sha256 = lambda data=b'': type('D', (), {'hexdigest': staticmethod(lambda: _mm_sha256_hex(data)), 'digest': staticmethod(lambda: bytes.fromhex(_mm_sha256_hex(data)))})()
    _mm_put_module('hashlib', _mm_hashlib)

try:
    import md5
except Exception:
    _mm_md5mod = _MM_HashMod('md5')
    _mm_put_module('md5', _mm_md5mod)

try:
    import hmac
except Exception:
    _mm_hmacmod = type('Mod', (), {'new': staticmethod(_mm_hmac_new)})()
    _mm_put_module('hmac', _mm_hmacmod)

try:
    import threading
except Exception:
    class _MMLock(object):
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def acquire(self, *a): return True
        def release(self): pass

    class _MMLocal(object):
        def __getattr__(self, name): return None

    class _MMThread(object):
        def __init__(self, target=None, args=(), daemon=False, name=None):
            self.target, self.args = target, args
        def start(self): pass

    _mm_threading = type('Mod', (), {'Lock': _MMLock, 'RLock': _MMLock,
                                     'Semaphore': _MMLock, 'local': _MMLocal,
                                     'Thread': _MMThread})()
    _mm_put_module('threading', _mm_threading)

try:
    import concurrent.futures as _mm_cf
except Exception:
    _mm_cf = type('Mod', (), {})
    class _MMFuture(object):
        def result(self, timeout=None):
            raise RuntimeError('fallback')
    class _MMExecutor(object):
        def __init__(self, max_workers=None): pass
        def submit(self, fn, *a, **k): return _MMFuture()
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def shutdown(self, wait=False): pass
    def _mm_as_completed(futs):
        raise RuntimeError('fallback')
    _mm_cf.ThreadPoolExecutor = _MMExecutor
    _mm_cf.as_completed = _mm_as_completed
    _mm_put_module('concurrent', type('Pkg', (), {'futures': _mm_cf}))
    _mm_put_module('concurrent.futures', _mm_cf)

try:
    import http.cookiejar
except Exception:
    class _MMCookie(object):
        def __init__(self, *a, **k): pass
    _mm_http = type('Pkg', (), {})
    _mm_cookiejar = type('Mod', (), {'Cookie': _MMCookie})
    _mm_put_module('http', _mm_http)
    _mm_put_module('http.cookiejar', _mm_cookiejar)

try:
    import urllib.error
except Exception:
    try:
        import urllib.parse as _mm_up
        _mm_urllib = _mm_sys.modules.get('urllib')
        if _mm_urllib is None:
            _mm_urllib = type('Pkg', (), {'parse': _mm_up})
            _mm_put_module('urllib', _mm_urllib)
        _mm_err = type('Mod', (), {'HTTPError': type('HTTPError', (Exception,), {})})
        _mm_urllib.error = _mm_err
        _mm_put_module('urllib.error', _mm_err)
    except Exception:
        pass

try:
    import uuid
except Exception:
    class _MMUuid(object):
        @staticmethod
        def uuid4():
            rnd = bytearray()
            while len(rnd) < 16:
                rnd.append(int(time.time() * 1000) % 256)
            return type('U', (), {'hex': ''.join('%02x' % x for x in rnd)})()
    _mm_put_module('uuid', _MMUuid)

try:
    import secrets
except Exception:
    class _MMSecrets(object):
        @staticmethod
        def randbelow(n):
            return int(time.time() * 1000) % max(1, int(n))
        @staticmethod
        def token_hex(n):
            out = ''
            for _ in range(int(n)):
                out += '%02x' % (int(time.time() * 1000) % 256)
            return out
    _mm_put_module('secrets', _MMSecrets)

try:
    import struct
except Exception:
    class _MMStruct(object):
        @staticmethod
        def pack(fmt, *vals):
            if fmt == '>QQ':
                return vals[0].to_bytes(8, 'big') + vals[1].to_bytes(8, 'big')
            if fmt == '>Q':
                return vals[0].to_bytes(8, 'big')
            if fmt == '>I':
                return vals[0].to_bytes(4, 'big')
            return b''
    _mm_put_module('struct', _MMStruct)

try:
    import ssl
except Exception:
    _mm_ssl = type('Mod', (), {'CERT_NONE': 0})
    _mm_ssl.create_default_context = lambda *a, **k: None
    _mm_put_module('ssl', _mm_ssl)

try:
    import gzip
except Exception:
    _mm_put_module('gzip', type('Mod', (), {'decompress': staticmethod(lambda data: (_ for _ in ()).throw(RuntimeError('gzip unavailable')))}))

try:
    import zlib
except Exception:
    _mm_put_module('zlib', type('Mod', (), {'decompress': staticmethod(lambda data: (_ for _ in ()).throw(RuntimeError('zlib unavailable')))}))

try:
    import binascii
except Exception:
    _mm_binascii = type('Mod', (), {})
    _mm_binascii.unhexlify = lambda s: bytes.fromhex(s.decode() if isinstance(s, bytes) else s)
    _mm_binascii.hexlify = lambda b: bytes.fromhex(bytes(b).hex()).upper()
    _mm_put_module('binascii', _mm_binascii)

try:
    import os
except Exception:
    class _MMOs(object):
        @staticmethod
        def urandom(n):
            return bytes(int(time.time() * 1000) % 256 for _ in range(int(n)))
    _mm_put_module('os', _MMOs)


import hashlib
import json
import re
import ssl
import time
import datetime
import urllib.error
import urllib.parse
import urllib.request


try:
    import requests as _requests
    try:
        from urllib3.disable_warnings import disable_warnings as _dw
        from urllib3.exceptions import InsecureRequestWarning as _IRW
        _dw(_IRW)
    except Exception:
        pass
except Exception:
    _requests = None

try:
    from base.spider import Spider as _BaseSpider
except Exception:
    try:
        from base.spider import BaseSpider as _BaseSpider
    except Exception:
        _BaseSpider = object

PC_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
         "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
MOBILE_UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 15_0 like Mac OS X) "
             "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.0 Mobile/15E148 Safari/604.1")
ANDROID_UA = ("Mozilla/5.0 (Linux; Android 11; M2012K11AC Build/RKQ1.211119.001) "
              "AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36")
TIMEOUT = 12



PRIORITY = {"mgtv": 0, "bili": 1, "qq": 2, "iqiyi": 3, "youku": 4}


PLATFORM_NAME = {"qq": "腾讯官方", "mgtv": "芒果官方", "iqiyi": "爱奇艺官方",
                 "youku": "优酷官方", "bili": "哔哩官方"}


def _play_from(pf):

    return PLATFORM_NAME.get(pf, "爱优腾芒哔")


CATE_MAP = {
    "recommend": [("qq", "movie"), ("qq", "tv"), ("qq", "variety"), ("mgtv", "2"), ("iqiyi", "1"), ("bili", "rank2"), ("youku", "电视剧")],
    "movie":     [("qq", "movie"), ("mgtv", "3"), ("iqiyi", "1"), ("iqiyi", "16"), ("bili", "2"), ("youku", "电影")],
    "tv":        [("qq", "tv"), ("mgtv", "2"), ("iqiyi", "2"), ("bili", "5"), ("youku", "电视剧")],
    "variety":   [("qq", "variety"), ("mgtv", "1"), ("iqiyi", "6"), ("bili", "7"), ("youku", "综艺")],
    "cartoon":   [("qq", "cartoon"), ("mgtv", "50"), ("iqiyi", "4"), ("bili", "1"), ("bili", "4"), ("youku", "动漫")],
    "doco":      [("qq", "doco"), ("mgtv", "51"), ("iqiyi", "3"), ("bili", "3"), ("youku", "纪录片")],
    "child":     [("qq", "child"), ("mgtv", "10"), ("mgtv", "115"), ("iqiyi", "15"), ("youku", "少儿")],
    "short":     [("qq", "short"), ("iqiyi", "35")],
    "manju":     [("iqiyi", "37")],
    "sports":    [("qq", "sports"), ("youku", "体育")],
    "midvideo":  [("qq", "midvideo")],
    "pettv":     [("qq", "pettv")],
}

# 优酷配置（移植自优酷.py，去掉 Crypto 依赖，改用 hashlib）
YK_HOST = "https://www.youku.com"
YK_SEARCH = "https://search.youku.com"
YK_ACS = "https://acs.youku.com"
YK_VINFO = "https://v.youku.com"
YK_APPKEY = "24679788"
YK_UA = ("Mozilla/5.0 (; Windows 10.0.26100.3194_64 ) AppleWebKit/537.36 "
         "(KHTML, like Gecko) Chrome/93.0.4577.82 Electron/14.2.0 Safari/537.36 "
         "Node/14.17.0 YoukuDesktop/9.2.60 UOSYouku")
YK_COOKIE = {"__ysuid": "17416134165380iB", "__aysid": "1741613416541WbD",
             "xlly_s": "1", "isI18n": "false", "cna": "bNdVIKmmsHgCAXW9W6yrQ1/s"}
YK_COOKIE_STR = "; ".join("%s=%s" % (k, v) for k, v in YK_COOKIE.items())
# 优酷请求头统一带 Cookie，避免设备端被风控返回空
YK_HEADERS = {"User-Agent": YK_UA, "Referer": YK_HOST + "/", "Cookie": YK_COOKIE_STR,
              "Accept": "application/json, text/plain, */*"}
# 分类接口失败时的兜底搜索词（按频道）
YK_FALLBACK_KW = {"电影": "电影", "电视剧": "电视剧", "综艺": "综艺", "动漫": "动漫",
                  "纪录片": "纪录片", "少儿": "少儿", "体育": "体育"}
YK_UTDID = "ZYmGMAAAACkDAMU8hbiMmYdd"
QQ_CHAN = {"movie": 100173, "tv": 100113, "variety": 100109, "cartoon": 100119,
           "child": 100150, "doco": 100105, "short": 120188, "sports": 100103,
           "midvideo": 110852, "pettv": 100302}

CATEGORIES = [

    ("tv", "剧集"),("cartoon", "动漫"), ("movie", "电影"),  ("variety", "综艺"), 
    ("doco", "记录"), ("child", "少儿"), ("short", "短剧"), ("manju", "漫剧"),
    ("sports", "体育"), ("midvideo", "中视频"), ("pettv", "宠物"),
]

FILTERS = {
    "movie": [
        {"key": "itype", "name": "类型", "value": [{"n": "全部", "v": "-1"}, {"n": "动作", "v": "4"}, {"n": "喜剧", "v": "3"}, {"n": "爱情", "v": "5"}, {"n": "科幻", "v": "12"}, {"n": "犯罪", "v": "6"}, {"n": "冒险", "v": "7"}, {"n": "恐怖", "v": "11"}, {"n": "动画", "v": "15"}, {"n": "战争", "v": "8"}, {"n": "悬疑", "v": "10"}, {"n": "灾难", "v": "25"}, {"n": "青春", "v": "26"}]},
        {"key": "iarea", "name": "地区", "value": [{"n": "全部", "v": "-1"}, {"n": "内地", "v": "100024"}, {"n": "中国香港", "v": "100025"}, {"n": "中国台湾", "v": "100026"}, {"n": "美国", "v": "100029"}, {"n": "日本", "v": "100027"}, {"n": "韩国", "v": "100028"}, {"n": "泰国", "v": "100031"}, {"n": "印度", "v": "100030"}, {"n": "英国", "v": "15"}, {"n": "法国", "v": "16"}, {"n": "德国", "v": "17"}, {"n": "加拿大", "v": "18"}, {"n": "其他", "v": "100033"}]},
        {"key": "iyear", "name": "年份", "value": [{"n": "全部", "v": "-1"}, {"n": "即将上线", "v": "999"}, {"n": "2026", "v": "2026"}, {"n": "2025", "v": "2025"}, {"n": "2024", "v": "2024"}, {"n": "2023", "v": "2023"}, {"n": "2022", "v": "2022"}, {"n": "2021", "v": "2021"}, {"n": "2020", "v": "2020"}, {"n": "2019", "v": "20"}, {"n": "2018", "v": "2018"}, {"n": "更早", "v": "10"}]},
    ],
    "tv": [
        {"key": "itype", "name": "类型", "value": [{"n": "全部", "v": "-1"}, {"n": "爱情", "v": "1"}, {"n": "都市", "v": "2"}, {"n": "青春", "v": "3"}, {"n": "奇幻", "v": "4"}, {"n": "武侠", "v": "5"}, {"n": "古装", "v": "6"}, {"n": "科幻", "v": "7"}, {"n": "悬疑", "v": "14"}, {"n": "喜剧", "v": "13"}, {"n": "军旅", "v": "11"}, {"n": "家庭", "v": "12"}]},
        {"key": "iarea", "name": "地区", "value": [{"n": "全部", "v": "-1"}, {"n": "内地", "v": "0"}, {"n": "中国香港", "v": "14"}, {"n": "中国台湾", "v": "4"}, {"n": "美国", "v": "8"}, {"n": "韩国", "v": "5"}, {"n": "日本", "v": "10"}, {"n": "其他", "v": "9999"}]},
        {"key": "iyear", "name": "年份", "value": [{"n": "全部", "v": "-1"}, {"n": "2026", "v": "2026"}, {"n": "2025", "v": "2025"}, {"n": "2024", "v": "2"}, {"n": "2023", "v": "3"}, {"n": "2022", "v": "4"}, {"n": "2021", "v": "5"}, {"n": "更早", "v": "9"}]},
    ],
    "variety": [
        {"key": "itype", "name": "类型", "value": [{"n": "全部", "v": "-1"}, {"n": "游戏", "v": "10"}, {"n": "脱口秀", "v": "2"}, {"n": "音乐舞台", "v": "11"}, {"n": "情感", "v": "12"}, {"n": "喜剧", "v": "14"}, {"n": "美食", "v": "19"}, {"n": "竞技", "v": "24"}, {"n": "访谈", "v": "3"}, {"n": "亲子", "v": "17"}]},
        {"key": "iarea", "name": "地区", "value": [{"n": "全部", "v": "-1"}, {"n": "国内", "v": "1"}, {"n": "海外", "v": "2"}]},
        {"key": "iyear", "name": "年份", "value": [{"n": "全部", "v": "-1"}, {"n": "2026", "v": "2026"}, {"n": "2025", "v": "2025"}, {"n": "2024", "v": "2024"}, {"n": "2023", "v": "2023"}, {"n": "2022", "v": "2022"}, {"n": "2021", "v": "2021"}, {"n": "更早", "v": "99"}]},
    ],
    "cartoon": [
        {"key": "itype", "name": "类型", "value": [{"n": "全部", "v": "-1"}, {"n": "玄幻", "v": "9"}, {"n": "科幻", "v": "4"}, {"n": "奇幻", "v": "21"}, {"n": "武侠", "v": "13"}, {"n": "仙侠", "v": "23"}, {"n": "都市", "v": "24"}, {"n": "恋爱", "v": "7"}, {"n": "搞笑", "v": "1"}, {"n": "冒险", "v": "2"}]},
        {"key": "iarea", "name": "地区", "value": [{"n": "全部", "v": "-1"}, {"n": "内地", "v": "1"}, {"n": "日本", "v": "2"}, {"n": "欧美", "v": "3"}, {"n": "其他", "v": "4"}]},
        {"key": "iyear", "name": "年份", "value": [{"n": "全部", "v": "-1"}, {"n": "2026", "v": "2026"}, {"n": "2025", "v": "2025"}, {"n": "2024", "v": "2024"}, {"n": "2023", "v": "2023"}, {"n": "2022", "v": "2022"}, {"n": "2021", "v": "2021"}, {"n": "更早", "v": "10"}]},
    ],
}


def _md5(s):
    try:
        return hashlib.md5(str(s).encode("utf-8")).hexdigest()
    except Exception:
        return ""


def _parse_sort_time(*values):

    for v in values:
        s = str(v or "").strip()
        if not s:
            continue

        m = re.search(r"(\d{4})年(\d{1,2})月(\d{1,2})日", s)
        if m:
            try:
                return int(datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3))).strftime("%Y%m%d"))
            except Exception:
                pass

        m = re.search(r"(\d{4})[-/](\d{1,2})[-/](\d{1,2})", s)
        if m:
            try:
                return int(datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3))).strftime("%Y%m%d"))
            except Exception:
                pass

        if re.fullmatch(r"\d{4}", s):
            return int(s) * 10000
    return 0


def _log(*a):
    pass  # 静默，避免污染加载器输出


def _ssl_ctx():
    try:
        c = ssl.create_default_context()
        c.check_hostname = False
        c.verify_mode = ssl.CERT_NONE
        return c
    except Exception:
        return None


_SSL_CTX = _ssl_ctx()


def _urlopen(req, timeout):
    try:
        if _SSL_CTX is not None:
            return urllib.request.urlopen(req, timeout=timeout, context=_SSL_CTX)
    except Exception:
        pass
    return urllib.request.urlopen(req, timeout=timeout)


class Http(object):


    def __init__(self):
        self._sess = None
        self._yk = None  # 优酷专用会话（带 cookie + mtop 签名）
        self._yk_ctoken_at = 0
        if _requests is not None:
            try:
                self._sess = _requests.Session()
            except Exception:
                self._sess = None
            try:
                self._yk = _requests.Session()
                self._yk.headers.update({"User-Agent": YK_UA, "Referer": YK_HOST + "/"})
                self._yk.cookies.update(YK_COOKIE)
            except Exception:
                self._yk = None

    # ------ 优酷 mtop 网关 ------
    def yk_ctoken(self):
        """获取 _m_h5_tk cookie（mtop 签名令牌）。"""
        if self._yk is None:
            return
        try:
            self._yk.get(YK_ACS + "/h5/mtop.ykrec.recommendservice.recommend/1.0/?jsv=2.6.1&appKey=" + YK_APPKEY,
                         timeout=TIMEOUT, verify=False)
            self._yk_ctoken_at = time.time()
        except Exception as e:
            _log("yk ctoken", e)

    def yk_getdata(self, url, params, recursion=0):
        """优酷 mtop 签名请求。用 hashlib 替代 Crypto.Hash.MD5。"""
        if self._yk is None:
            raise IOError("requests unavailable")
        if not self._yk.cookies.get("_m_h5_tk") or time.time() - self._yk_ctoken_at > 3600:
            self.yk_ctoken()
        data = json.dumps(params, ensure_ascii=False, separators=(",", ":"))
        t = int(time.time() * 1000)
        token = (self._yk.cookies.get("_m_h5_tk") or "").split("_")[0]
        sign = _md5("%s&%d&%s&%s" % (token, t, YK_APPKEY, data))
        r = self._yk.get(url, params={"appKey": YK_APPKEY, "t": t, "sign": sign, "data": data},
                         timeout=TIMEOUT, verify=False)
        txt = r.text
        if "令牌过期" in txt or "TOKEN_EXPIRED" in txt:
            if recursion >= 3:
                raise IOError("yk token expired")
            self.yk_ctoken()
            return self.yk_getdata(url, params, recursion + 1)
        return json.loads(txt)

    def get(self, url, headers=None, data=None, json_body=False, timeout=None, method=None):
        headers = headers or {}
        timeout = timeout or TIMEOUT
        last = ""
        # 通道1: requests
        if self._sess is not None:
            for _i in range(2):
                try:
                    kw = dict(headers=headers, timeout=timeout, verify=False, allow_redirects=True)
                    if data is not None:
                        if json_body or (headers.get("Content-Type", "").startswith("application/json")):
                            kw["json"] = data
                        else:
                            kw["data"] = data
                    m = (method or ("POST" if data is not None else "GET")).upper()
                    r = self._sess.request(m, url, **kw)
                    if r.status_code < 400:
                        return r.text
                    last = "HTTP %s" % r.status_code
                except Exception as e:
                    last = str(e)[:80]
                time.sleep(0.15)
        # 通道2: urllib
        body = None
        if data is not None:
            if json_body or (headers.get("Content-Type", "").startswith("application/json")):
                body = json.dumps(data, ensure_ascii=False).encode("utf-8")
            else:
                body = urllib.parse.urlencode(data).encode("utf-8")
        for _i in range(2):
            try:
                req = urllib.request.Request(url, data=body, headers=headers,
                                             method=method or ("POST" if body is not None else "GET"))
                with _urlopen(req, timeout) as r:
                    raw = r.read()
                    enc = (r.headers.get("Content-Encoding") or "").lower()
                if raw[:2] == b"\x1f\x8b" or "gzip" in enc:
                    try:
                        import gzip
                        raw = gzip.decompress(raw)
                    except Exception:
                        pass
                return raw.decode("utf-8", "ignore")
            except urllib.error.HTTPError as e:
                last = "HTTP %s" % e.code
            except Exception as e:
                last = str(e)[:80]
            time.sleep(0.15)
        raise IOError(last or "network error")

    def json(self, *a, **kw):
        return json.loads(self.get(*a, **kw))


# ---------------- 工具 ----------------
def _clean(s):
    return re.sub(r"\s+", " ", str(s or "")).replace("&nbsp;", " ").strip()


def _norm_title(t):
    if not t:
        return ""
    t = re.sub(r"<[^>]+>", "", str(t))

    return re.sub(r"[^\w]+", "", t).lower()


def _abs(url, host="https:"):
    url = str(url or "").strip().replace("&amp;", "&")
    if url.startswith("http"):
        return url
    if url.startswith("//"):
        return "https:" + url
    return url


def _merge_results(results):

    mp, order = {}, []
    for it in results:
        key = _norm_title(it.get("title"))
        if not key:
            continue
        if key not in mp:
            mp[key] = it
            order.append(key)
        else:
            op = str(mp[key].get("url", "")).split("__")[0]
            np = str(it.get("url", "")).split("__")[0]
            if PRIORITY.get(np, 99) < PRIORITY.get(op, 99):
                mp[key] = it
    deduped = [mp[k] for k in order]

    def _pf(it):
        return str(it.get("url", "")).split("__")[0]


    timed = sorted([int(it.get("_sort") or 0) for it in deduped if it.get("_sort")])
    base = timed[len(timed) // 2] if timed else 20250101
    untimed_idx = 0
    for it in deduped:
        if not it.get("_sort"):
            it["_sort"] = base - untimed_idx * 100
            untimed_idx += 1


    pool = sorted(deduped, key=lambda x: int(x.get("_sort") or 0), reverse=True)


    out = []
    run_pf, run_cnt = "", 0
    while pool:
        it = pool[0]
        pf = _pf(it)
        if pf == run_pf and run_cnt >= 2:
            swap = None
            for j in range(1, len(pool)):
                if _pf(pool[j]) != pf:
                    swap = j
                    break
            it = pool.pop(swap) if swap is not None else pool.pop(0)
            pf = _pf(it)
        else:
            pool.pop(0)
        out.append(it)
        run_pf, run_cnt = (pf, run_cnt + 1) if pf == run_pf else (pf, 1)
    return out


def _card(item):
    pic = _abs(item.get("pic_url") or item.get("img") or "")
    return {
        "vod_id": item.get("url", ""),
        "vod_name": _clean(item.get("title")),
        "vod_pic": pic,
        "vod_remarks": _clean(item.get("remark") or item.get("desc") or ""),
    }




# 【 8 家外挂 4K 线路】 — 河豚/山楂/多多/4KAV/看剧/华谊/橘汁/小苹果

import threading as _plug_threading
import binascii as _plug_binascii
import base64 as _plug_base64
import hashlib as _plug_hashlib
import json as _plug_json
import re as _plug_re
import time as _plug_time
import os as _plug_os
try:
    from Crypto.Cipher import AES as _PLUG_AES
    from Crypto.Util.Padding import unpad as _plug_unpad, pad as _plug_pad
    from Crypto.PublicKey import RSA as _PLUG_RSA
    from Crypto.Cipher import PKCS1_v1_5 as _PLUG_PKCS1
    HAS_CRYPTO = True
except Exception:
    HAS_CRYPTO = False
    _PLUG_AES = _plug_unpad = _plug_pad = _PLUG_RSA = _PLUG_PKCS1 = None
try:
    import requests as _plug_requests2
except Exception:
    _plug_requests2 = None
from http.cookiejar import Cookie as _plug_Cookie
from concurrent.futures import ThreadPoolExecutor as _PlugPool

# 小影外挂块依赖的顶层名映射
AES = _PLUG_AES
unpad = _plug_unpad
requests = _plug_requests2
threading = _plug_threading
ThreadPoolExecutor = _PlugPool
import copy as copy
import hmac as hmac
import secrets as secrets
import struct as struct
import uuid as uuid
import random as random
binascii = _plug_binascii
base64 = _plug_base64
hashlib = _plug_hashlib
json = _plug_json
re = _plug_re
time = _plug_time
Cookie = _plug_Cookie
urllib3 = None
try:
    import urllib3 as _u3
    urllib3 = _u3
    try:
        _u3.disable_warnings(_u3.exceptions.InsecureRequestWarning)
    except Exception:
        pass
except Exception:
    pass

try:
    import requests as _plug_requests
except Exception:
    _plug_requests = None
SESSION = _plug_requests.Session() if _plug_requests else None

_PUNCT_RE = re.compile(r'[\s\u3000·・:：,，、。．.！!？?（）()【】\[\]{}<>《》"\'~～—\-_/|]+')


def text(value):
    return '' if value is None else str(value).strip()


def object_of(value):
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
        except Exception:
            return {}
        return parsed if isinstance(parsed, dict) else {}
    return {}


def norm_key(value):

    s = text(value)
    if not s:
        return ''
    chars = []
    for ch in s:
        code = ord(ch)
        if code == 0x3000:
            chars.append(' ')
        elif 0xFF01 <= code <= 0xFF5E:
            chars.append(chr(code - 0xFEE0))
        else:
            chars.append(ch)
    s = ''.join(chars).lower()
    return _PUNCT_RE.sub('', s)


_GL_STRIP = ('剧场版', '电影版', '电影', '剧版')
_GL_MAX_CACHE = 300


def _gl_year_of(value):
    m = re.search(r'(19|20)\d{2}', text(value))
    return m.group(0) if m else ''


def _gl_core(value):
    key = norm_key(value)
    for word in _GL_STRIP:
        key = key.replace(word, '')
    return key


def _gl_tier(query, cand):

    q, c = _gl_core(query), _gl_core(cand)
    if not q or not c:
        return 9
    if q == c:
        return 0
    if q in c or c in q:
        return 1 if min(len(q), len(c)) >= max(len(q), len(c)) * 0.5 else 9
    return 9


# 【 线路改名 / 删除路线 / 排序】

LINE_RENAME = {

    '腾讯': '腾讯',    # 影探 CMS 详情直接给显示名"腾讯"
    'qq': '腾讯',      # 保险：万一哪条线路给的是代码名 qq
    '芒果': '芒果',
    'mgtv': '芒果',
    'BL线路': '哔哩',
    'bilibili': '哔哩',
    '爱奇艺': '爱奇艺',
    '优酷': '优酷2K',
    '联通云': '百度云',
    '移动云': '移动云',
    '天翼云': '天翼云',
    '高码云': '高码云',
    '4K(BD)': '联通云',
    '4K(YD)': '移动云',
    '4K(123)': '天翼云',
    'GM': '高码云',
    '咕噜·新咕噜4K':'咕噜',
    '蓝光4K':'海豚',
    '蓝光4K【推荐】':'推荐',
    '小腾4K':'腾讯',
    '小芒4K':'芒果',
    '4K':'恒轩',
    '华谊4K':'华谊',
    '橘子4K':'橘子',
    '尊享4k':'猎手',
    '4K-官方线路C':'锦门',
    '4K-MJ':'三河',
    'ZJ4K':'多多',
    '专享4K-Y':'看剧',
    '真蓝光4K':'苹果',

    '腾讯视频': '腾讯',
    '优酷视频': '优酷',
    '哔哩哔哩': '哔哩',
}

LINE_DROP = (
        # 示例：把这两条藏掉
)


LINE_ORDER = (
    # ---- 第一梯队（实测 <1s 秒开）----
    '恒轩',              
    '河豚',              
    '小哔',              
    '腾讯',            
    '推荐',            
    '腾讯',              
    '猎手',            
    '多多',              
    '芒果',              
    # ---- 第二梯队（实测 1~3s）----
    '芒果',            
    '苹果',            
    '猎手',            
    '猎手',            
    '移动',              
    '天翼',              
    '哔哩',              
    '百度',              
    '高码',              
    '4KAV',                
    '看剧',            
    '华谊',              
    '橘汁',              
    # ---- 第三梯队（实测 3s+，建议靠后）----
    '咕噜',              
    '爱奇艺',            
    '优酷',              
)
_LINE_RANK = dict((n.lower(), i) for i, n in enumerate(LINE_ORDER))

_LINE_RANK_RAW = {}
for _raw, _disp in LINE_RENAME.items():
    if _disp.lower() in _LINE_RANK:
        _LINE_RANK_RAW[_raw.lower()] = _LINE_RANK[_disp.lower()]


def _line_drop(name):

    nm = str(name or '')
    try:
        for key in LINE_DROP:
            if key and str(key).lower() in nm.lower():
                return True
    except Exception:
        pass
    return False


def _reorder_lines(vod):

    froms = text(vod.get('vod_play_from')).split('$$$')
    urls = text(vod.get('vod_play_url')).split('$$$')
    if len(froms) != len(urls):
        return
    if LINE_DROP:
        kept = []
        for f, u in zip(froms, urls):
            raw = f.strip()
            disp = LINE_RENAME.get(raw, raw)
            if _line_drop(raw) or _line_drop(disp):
                continue
            kept.append((f, u))
        froms = [x[0] for x in kept]
        urls = [x[1] for x in kept]
        if not froms:
            vod['vod_play_from'] = ''
            vod['vod_play_url'] = ''
            return

        vod['vod_play_from'] = '$$$'.join(froms)
        vod['vod_play_url'] = '$$$'.join(urls)
    if len(froms) <= 1:
        return
    pairs = []
    for f, u in zip(froms, urls):
        raw = f.strip()
        nf = LINE_RENAME.get(raw, f)
        rank = _LINE_RANK.get(nf.lower())
        if rank is None:
            rank = _LINE_RANK_RAW.get(raw.lower(), len(LINE_ORDER))
        pairs.append((nf, u, rank))
    pairs.sort(key=lambda p: p[2])
    vod['vod_play_from'] = '$$$'.join(p[0] for p in pairs)
    vod['vod_play_url'] = '$$$'.join(p[1] for p in pairs)
SPEED_SORT = False

# 【河豚 蓝光4K 线路】
import random as _ht_random
import uuid as _ht_uuid
import threading as _ht_threading

try:
    from Crypto.PublicKey import RSA as _ht_RSA
    from Crypto.Cipher import PKCS1_v1_5 as _ht_PKCS1
    from Crypto.Util.Padding import pad as _ht_pad
except Exception:
    _ht_RSA = _ht_PKCS1 = _ht_pad = None

HT_CONFIG_URLS = []                       
HT_HOST_DEFAULT = 'http://43.241.18.119:18004'   
HT_HOST_FIXED = ''                        
HT_COMMON_KEY = 'ed5fdsgucxumegqa'        
HT_PUBKEY = ('MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCr8SzZhjYy+rsya1K09t8d2K50pWFoBkgUqMpKOiW+3IEVKd4eTdvg9'
             'RSOjQ82kypL6R9BnsmrS1V8s4PVDwjQbUtYhTPPC9Hz16qY7rpD6m0d2vr09/UpWQ5uOy9PR0QTrsioveZ+DIe9jc3C+zB'
             'Cu/kZSY/R8stwJoiitki3gwIDAQAB')
HT_SAFE_CODE = 'V04XQZNYRWN6T0JODZFIAG5CTZB3PT0='    
HT_DATA_IV = 'OC1A06E197EF10CF3F6058CA7A803B5E'      
HT_TOKEN = '河豚@'
HT_TTL_OK = 600
HT_TTL_MISS = 120
HT_TTL_RETRY = 120
HT_TIMEOUT = 12
HT_DEBUG = False

_ht_lock = _ht_threading.Lock()
_ht_tls = _ht_threading.local()          
_ht_state = {'host': '', 'dynkey': '', 'ready': False}
_ht_cache = {}
_ht_pool = ThreadPoolExecutor(1)


def _ht_say(*parts):
    if HT_DEBUG:
        print('小影4K·河豚：%s' % ' '.join(str(p) for p in parts))


def _ht_is_video(url):
    return bool(re.search(r'(?i)\.(?:mp4|m3u8|flv|mkv|avi|ts|mov|mpd)(?:\?.*)?$', str(url or '')))


def _ht_varint(value):
    value = int(value)
    out = bytearray()
    while value > 0x7f:
        out.append((value & 0x7f) | 0x80)
        value >>= 7
    out.append(value)
    return bytes(out)


def _ht_pb_int(field, value):
    return _ht_varint(field << 3) + _ht_varint(value)


def _ht_pb_bytes(field, value):
    if isinstance(value, str):
        value = value.encode('utf-8')
    return _ht_varint((field << 3) | 2) + _ht_varint(len(value)) + value


def _ht_read_varint(data, pos):
    value = 0
    shift = 0
    while pos < len(data):
        b = data[pos]
        pos += 1
        value |= (b & 0x7f) << shift
        if not b & 0x80:
            return value, pos
        shift += 7
    raise ValueError('bad varint')


def _ht_pb_parse(data):
    fields = {}
    pos = 0
    while pos < len(data):
        key, pos = _ht_read_varint(data, pos)
        field, wire = key >> 3, key & 7
        if wire == 0:
            value, pos = _ht_read_varint(data, pos)
        elif wire == 1:
            value = data[pos:pos + 8]
            pos += 8
        elif wire == 2:
            size, pos = _ht_read_varint(data, pos)
            value = data[pos:pos + size]
            pos += size
        elif wire == 5:
            value = data[pos:pos + 4]
            pos += 4
        else:
            raise ValueError('wire %s' % wire)
        fields.setdefault(field, []).append(value)
    return fields


def _ht_first(fields, number, default=b''):
    values = fields.get(number)
    return values[0] if values else default


def _ht_text(value):
    if isinstance(value, bytes):
        return value.decode('utf-8', 'ignore')
    return str(value or '')


def _ht_random_str(length):
    chars = '1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
    return ''.join(_ht_random.choice(chars) for _ in range(max(0, length - 1))) + '='


def _ht_aes_ecb_enc(data, key):
    cipher = AES.new(key.encode('utf-8'), AES.MODE_ECB)
    return base64.b64encode(cipher.encrypt(_ht_pad(data.encode('utf-8'), AES.block_size))).decode('utf-8')


def _ht_aes_cbc_hex(data, key):
    key_b = key.encode('utf-8')
    cipher = AES.new(key_b, AES.MODE_CBC, iv=key_b)
    return cipher.encrypt(_ht_pad(data.encode('utf-8'), AES.block_size)).hex()


def _ht_rsa_enc(data, public_key_b64=None):
    der = base64.b64decode(public_key_b64 or HT_PUBKEY)
    key = _ht_RSA.import_key(der)
    return base64.b64encode(_ht_PKCS1.new(key).encrypt(data.encode('utf-8'))).decode('utf-8')


def _ht_device():
    uid = _ht_uuid.uuid4().hex.upper()
    version = '7.0.0.2'
    return {
        'country': 'CN', 'vName': version, 'cpuId': 'MT6893Z%2FCZA', 'young': 0,
        'facturer': 'Xiaomi', 'pkg': 'com.djlxxl.xcydzkj', 'uuid': uid,
        'resolution': '1080x2272', 'mac': '02%3A00%3A00%3A00%3A00%3A00', 'abid': '397',
        'model': 'M2012K11AC', 'plat': 'android', 'udid': uid, 'dpi': '440', 'net': '1',
        'lang': 'zh', 'brand': 'Xiaomi', 'density': '2.75', 'appName': '河豚',
        'cpu': 'arm64-v8a', 'chid': '10000', 'carrier': '%E8%81%94%E9%80%9A',
        '_vOsCode': 30, 'vOs': '11', 'v': 1, 'tenantId': '',
        'vApp': version.replace('.', ''), 'device': 0, 'androidID': uid.lower()[:16],
    }


def _ht_pub_headers():
    ts = int(time.time() * 1000)
    random_str = _ht_random_str(16)
    device = _ht_device()
    device['sig'] = _ht_rsa_enc(str(ts) + random_str + device.get('vApp') or '3019',
                                _ht_state.get('dynkey') or HT_PUBKEY)
    device['random_str'] = random_str
    device['timestamp'] = ts
    sig23 = _ht_aes_ecb_enc(str(ts) + random_str, HT_DATA_IV)
    device['sig2'] = sig23[:8]
    device['sig3'] = sig23[8:]
    params = _ht_aes_cbc_hex(json.dumps(device, ensure_ascii=False, separators=(',', ':')), HT_COMMON_KEY)
    return {
        'User-Agent': 'okhttp/3.12.1', 'Accept': 'application/x-protobuf',
        'Content-Type': 'application/x-protobuf',
        'publicParams': json.dumps({'paramsData': params}, ensure_ascii=False, separators=(',', ':')),
    }


def _ht_secure_body(params):
    ts = int(time.time() * 1000)
    random8 = _ht_random_str(8)
    fake20 = _ht_random_str(20)
    query = '&'.join('%s=%s' % (k, v) for k, v in params.items() if v is not None and str(v) != '')
    encrypted = random8 + _ht_aes_ecb_enc(query + str(ts), HT_SAFE_CODE)
    return b''.join([
        _ht_pb_bytes(1, encrypted[:20]), _ht_pb_bytes(2, encrypted[20:]),
        _ht_pb_bytes(3, fake20), _ht_pb_int(4, ts), _ht_pb_bytes(5, random8),
    ])


def _ht_post(path, body):
    if not _ht_ready():
        raise RuntimeError('河豚接口未就绪')
    rsp = SESSION.post(_ht_state['host'] + path, data=body, headers=_ht_pub_headers(), timeout=HT_TIMEOUT)
    rsp.raise_for_status()
    return rsp.content


def _ht_api_data(raw):
    return _ht_first(_ht_pb_parse(raw), 3, b'')


def _ht_load_dynkey():
    ts = int(time.time() * 1000)
    random_str = _ht_random_str(16)
    sign = _ht_rsa_enc(str(ts) + random_str, HT_PUBKEY)
    body = b''.join([
        _ht_pb_int(1, ts), _ht_pb_bytes(2, sign), _ht_pb_bytes(3, _ht_random_str(16)),
        _ht_pb_bytes(4, random_str), _ht_pb_bytes(5, _ht_random_str(16)),
    ])
    f = _ht_pb_parse(_ht_api_data(_ht_post('/api/v5/find/app/zone', body)))
    dynkey = ''.join(_ht_text(_ht_first(f, n)) for n in (2, 3, 4, 5))
    if dynkey:
        _ht_state['dynkey'] = dynkey
        _ht_say('动态密钥已更新')


def _ht_resolve_host():
    with _ht_lock:
        if _ht_state['ready']:
            return _ht_state['host']
        _ht_state['ready'] = True
    host = HT_HOST_FIXED or ''
    if not host:
        for u in HT_CONFIG_URLS:
            try:
                j = SESSION.get(u, timeout=8).json()
                host = text(j.get('domain')).strip().rstrip('/')
                if host:
                    break
            except Exception as e:
                _ht_say('配置获取失败', u, e)
    if not host:
        host = HT_HOST_DEFAULT
    with _ht_lock:
        _ht_state['host'] = host
    _ht_say('API host:', host)
    return host


def _ht_warm():
    try:
        _ht_resolve_host()
        _ht_load_dynkey()
    except Exception as e:
        _ht_say('预热失败', e)


def _ht_ready():

    if not _ht_state['host']:
        _ht_resolve_host()
    if not _ht_state['dynkey'] and not getattr(_ht_tls, 'ht_loading', False):
        _ht_tls.ht_loading = True
        try:
            _ht_load_dynkey()
        except Exception as e:
            _ht_say('动态密钥加载失败', e)
        finally:
            _ht_tls.ht_loading = False
    return bool(_ht_state['host'])


def _ht_search(name):
    raw = _ht_post('/api/proto/v5/drama/search',
                   _ht_secure_body({'searchKeys': name, 'page': '1', 'pagesize': '21'}))
    page = _ht_pb_parse(_ht_api_data(raw))
    out = []
    for item in page.get(1, []):
        if not isinstance(item, bytes):
            continue
        f = _ht_pb_parse(item)
        out.append({'id': str(_ht_first(f, 3, 0)), 'name': _ht_text(_ht_first(f, 5)),
                    'year': str(_ht_first(f, 14, ''))})
    return out


def _ht_detail_eps(mid):

    raw = _ht_post('/api/proto/v5/drama/getDetail', _ht_secure_body({'id': str(mid)}))
    f = _ht_pb_parse(_ht_api_data(raw))
    groups = {}
    for item in f.get(29, []):
        vf = _ht_pb_parse(item)
        title = _ht_text(_ht_first(vf, 2)) or '播放'
        path = _ht_text(_ht_first(vf, 4))
        source = _ht_text(_ht_first(vf, 9))
        quality = _ht_text(_ht_first(vf, 10)) or source or '未知'
        line_name = '%s (%s)' % (quality, source) if source and quality != source else quality
        if not path:
            continue
        if _ht_is_video(path):
            token = path
        else:
            token = base64.b64encode(json.dumps(
                {'vodPlayFrom': source, 'playUrl': path},
                ensure_ascii=False, separators=(',', ':')).encode('utf-8')).decode('ascii')
        groups.setdefault(line_name, []).append('%s$%s' % (title, token))
    picked = []
    for name in sorted(groups):
        if not name.strip().lower().startswith('蓝光4k'):
            continue
        label = '蓝光4K' if len(picked) == 0 else '蓝光4K·%d' % (len(picked) + 1)
        picked.append((label, groups[name]))
    return picked


def _htsz_tier(query, cand):

    q, c = _gl_core(query), _gl_core(cand)
    for w in ('剧场',):
        q = q.replace(w, '')
        c = c.replace(w, '')
    if not q or not c:
        return 9
    if q == c:
        return 0
    if q in c or c in q:
        return 1 if min(len(q), len(c)) >= max(len(q), len(c)) * 0.5 else 9
    return 9


def _htsz_queries(name):

    qs, seen = [], set()

    def add(q):
        q = text(q).strip()
        if q and q not in seen:
            seen.add(q)
            qs.append(q)

    add(name)
    try:
        add(_gl_core(name))
    except Exception:
        pass
    return qs


def _ht_lookup(name, year):
    cards = []
    for q in _htsz_queries(name):
        try:
            cards = _ht_search(q)
        except Exception as e:
            _ht_say('搜索出错', e)
            return 'retry', None
        if cards:
            break
    if not cards:
        _ht_say('「%s」搜索无结果' % name)
        return 'retry', None
    yq = _gl_year_of(year)
    cands = []
    for i, card in enumerate(cards[:30]):
        cname = text(card.get('name'))
        cid = text(card.get('id'))
        if not cname or not cid:
            continue
        tier = _htsz_tier(name, cname)
        if tier > 1:
            continue
        yc = _gl_year_of(card.get('year'))
        if yq and yc and yq != yc:
            continue
        if tier == 1 and not (yq and yc):
            continue
        cands.append((tier, i, cid))
    cands.sort()
    _ht_say('「%s」候选 %d' % (name, len(cands)))
    if not cands:
        return 'miss', None
    got = None
    for tier, i, mid in cands[:4]:
        try:
            lines = _ht_detail_eps(mid)
        except Exception:
            got = 'retry'
            continue
        if lines:
            _ht_say('「%s」命中 %s' % (name, '/'.join(l[0] for l in lines)))
            return 'ok', lines
        got = 'retry'
    _ht_say('「%s」无蓝光4K线路 %s' % (name, got or ''))
    return got or 'miss', None


def _ht_build(name, year):
    key = norm_key(name) + '|' + _gl_year_of(year)
    state, got = _ht_lookup(name, year)
    ttl = {'ok': HT_TTL_OK, 'miss': HT_TTL_MISS}.get(state, HT_TTL_RETRY)
    with _ht_lock:
        _ht_cache[key] = (got, time.time() + ttl)
        while len(_ht_cache) > _GL_MAX_CACHE:
            _ht_cache.pop(next(iter(_ht_cache)))
    return got


def _ht_attach(vod):
    name = text(vod.get('vod_name'))
    if not name:
        return
    if HT_TOKEN in str(vod.get('vod_play_url') or ''):
        return
    year = vod.get('vod_year')
    key = norm_key(name) + '|' + _gl_year_of(year)
    with _ht_lock:
        item = _ht_cache.get(key)
        if item and item[1] <= time.time():
            _ht_cache.pop(key, None)
            item = None
    got = item[0] if item else _ht_build(name, year)
    if not got:
        return None
    out = []
    for label, eps in got:
        play = '#'.join(e if '$' in e and e.split('$', 1)[1].startswith(HT_TOKEN)
                        else '%s$%s%s' % (e.split('$', 1)[0], HT_TOKEN, e.split('$', 1)[1])
                        if '$' in e else e for e in eps)
        if play:
            out.append((label, play))
    return out or None


def _ht_play(token):

    if token.startswith('http') and _ht_is_video(token):
        return token, {}
    params = json.loads(base64.b64decode(token).decode('utf-8'))
    raw = _ht_post('/api/proto/v5/videoUsableUrl', _ht_secure_body(params))
    f = _ht_pb_parse(_ht_api_data(raw))
    headers = {}
    for entry in f.get(6, []):
        ef = _ht_pb_parse(entry)
        k, v = _ht_text(_ht_first(ef, 1)), _ht_text(_ht_first(ef, 2))
        if k:
            headers[k] = v
    return _ht_text(_ht_first(f, 1)), headers




# 【 山楂 5 条 4K 线路】
import hashlib as _sz_hashlib
import hmac as _sz_hmac
import secrets as _sz_secrets
import struct as _sz_struct
import threading as _sz_threading
from urllib.parse import quote as _sz_quote

SZ_HOST_DEFAULT = 'http://43.248.128.122:578'
SZ_HOST_FIXED = ''
SZ_UA = 'okhttp/4.12.0'
SZ_APP_VERSION = '1.0.13'
SZ_VERSION_CODE = '13'
SZ_DEVICE_RISK = '5'
SZ_VERIFY_SIGN = '9D3F7BAD0E160DD63437A1D3267AE87C426700E376D505809E1055BBA42C15E9'
SZ_TOKEN = '山楂@'
SZ_LINES = ('蓝光4k【推荐】', '小腾4k', '小芒4k', '小哔4k', '4k')   
SZ_TTL_OK = 600
SZ_TTL_MISS = 180
SZ_TTL_RETRY = 150
SZ_TIMEOUT = 15
SZ_DEBUG = False

_sz_lock = _sz_threading.Lock()
_sz_state = {'dev': '', 'sid': '', 'sk': b'', 'bk': b'', 'sched': None, 'exp': 0.0}
_sz_search_cache = {}
_sz_play_cache = {}
_sz_cache = {}
_sz_pool = ThreadPoolExecutor(1)

# ---------------- P-256 椭圆曲线（纯 Python） ----------------
_SZ_P = 0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff
_SZ_A = _SZ_P - 3
_SZ_N = 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551
_SZ_GX = 0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296
_SZ_GY = 0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5


def _sz_add(p1, p2):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    x1, y1 = p1
    x2, y2 = p2
    if x1 == x2 and (y1 + y2) % _SZ_P == 0:
        return None
    if p1 == p2:
        lam = (3 * x1 * x1 + _SZ_A) * pow(2 * y1, _SZ_P - 2, _SZ_P) % _SZ_P
    else:
        lam = (y2 - y1) * pow(x2 - x1, _SZ_P - 2, _SZ_P) % _SZ_P
    x3 = (lam * lam - x1 - x2) % _SZ_P
    return x3, (lam * (x1 - x3) - y1) % _SZ_P


def _sz_mul(k, pt):
    r = None
    while k:
        if k & 1:
            r = _sz_add(r, pt)
        pt = _sz_add(pt, pt)
        k >>= 1
    return r


def _sz_ec_keypair():
    d = _sz_secrets.randbelow(_SZ_N - 1) + 1
    x, y = _sz_mul(d, (_SZ_GX, _SZ_GY))
    return d, b'\x04' + x.to_bytes(32, 'big') + y.to_bytes(32, 'big')


def _sz_ecdh(d, peer):
    x = int.from_bytes(peer[1:33], 'big')
    y = int.from_bytes(peer[33:65], 'big')
    sx, _ = _sz_mul(d, (x, y))
    return sx.to_bytes(32, 'big')


def _sz_hkdf(ikm, salt, info, n=32):
    prk = _sz_hmac.new(salt, ikm, _sz_hashlib.sha256).digest()
    out, t, i = b'', b'', 1
    while len(out) < n:
        t = _sz_hmac.new(prk, t + info + bytes([i]), _sz_hashlib.sha256).digest()
        out += t
        i += 1
    return out[:n]


# ---------------- AES-256 + GCM（纯 Python） ----------------
def _sz_xt(a):
    return ((a << 1) ^ 0x1B) & 0xFF if a & 0x80 else a << 1


def _sz_gmul(a, b):
    r = 0
    for _ in range(8):
        if b & 1:
            r ^= a
        b >>= 1
        a = _sz_xt(a)
    return r


def _sz_gen_sbox():
    exp = [0] * 512
    log = [0] * 256
    x = 1
    for i in range(255):
        exp[i] = x
        log[x] = i
        x ^= _sz_xt(x)
    for i in range(255, 512):
        exp[i] = exp[i - 255]
    sbox = [0x63] * 256
    for i in range(1, 256):
        inv = exp[255 - log[i]]
        s = inv
        for sh in range(1, 5):
            s ^= ((inv << sh) | (inv >> (8 - sh))) & 0xFF
        sbox[i] = s ^ 0x63
    return sbox


_SZ_SBOX = _sz_gen_sbox()
_SZ_M2 = [_sz_gmul(i, 2) for i in range(256)]
_SZ_M3 = [_sz_gmul(i, 3) for i in range(256)]
_SZ_RCON = [0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1B, 0x36, 0x6C, 0xD8, 0xAB]


def _sz_aes_expand(key):
    nk = len(key) // 4
    nr = nk + 6
    w = [list(key[4 * i:4 * i + 4]) for i in range(nk)]
    for i in range(nk, 4 * (nr + 1)):
        t = list(w[i - 1])
        if i % nk == 0:
            t = [_SZ_SBOX[b] for b in t[1:] + t[:1]]
            t[0] ^= _SZ_RCON[i // nk - 1]
        elif nk > 6 and i % nk == 4:
            t = [_SZ_SBOX[b] for b in t]
        w.append([w[i - nk][j] ^ t[j] for j in range(4)])
    return w, nr


def _sz_aes_block(sched, block):
    w, nr = sched
    st = list(block)
    for i in range(16):
        st[i] ^= w[i >> 2][i & 3]
    for rnd in range(1, nr + 1):
        for i in range(16):
            st[i] = _SZ_SBOX[st[i]]
        t = list(st)
        for r in range(1, 4):
            for c in range(4):
                st[4 * c + r] = t[4 * ((c + r) % 4) + r]
        if rnd != nr:
            for c in range(4):
                b = 4 * c
                a0, a1, a2, a3 = st[b], st[b + 1], st[b + 2], st[b + 3]
                st[b] = _SZ_M2[a0] ^ _SZ_M3[a1] ^ a2 ^ a3
                st[b + 1] = a0 ^ _SZ_M2[a1] ^ _SZ_M3[a2] ^ a3
                st[b + 2] = a0 ^ a1 ^ _SZ_M2[a2] ^ _SZ_M3[a3]
                st[b + 3] = _SZ_M3[a0] ^ a1 ^ a2 ^ _SZ_M2[a3]
        rk = 4 * rnd
        for i in range(16):
            st[i] ^= w[rk + (i >> 2)][i & 3]
    return bytes(st)


_SZ_R128 = 0xE1000000000000000000000000000000


def _sz_gcm_reduce(v, n):
    for _ in range(n):
        v = (v >> 1) ^ _SZ_R128 if v & 1 else v >> 1
    return v


def _sz_ghash(h, data):
    m = [0] * 16
    for j in range(1, 16):
        v = 0
        for k in range(4):
            if (j >> k) & 1:
                v ^= _sz_gcm_reduce(h, 3 - k)
        m[j] = v
    f = [_sz_gcm_reduce(j, 4) for j in range(16)]
    y = 0
    for i in range(0, len(data), 16):
        y ^= int.from_bytes(data[i:i + 16], 'big')
        acc = 0
        for n in range(31, -1, -1):
            acc = m[(y >> (124 - 4 * n)) & 0xF] ^ (acc >> 4) ^ f[acc & 0xF]
        y = acc
    return y


def _sz_aes_gcm_decrypt(sched, iv, blob):
    """blob = 密文 || 16 字节 tag，返回明文；tag 不匹配返回 None"""
    h = int.from_bytes(_sz_aes_block(sched, b'\x00' * 16), 'big')
    c, tag = blob[:-16], blob[-16:]
    j0 = iv + b'\x00\x00\x00\x01'
    ctr = int.from_bytes(j0, 'big')
    out = bytearray()
    for i in range(0, len(c), 16):
        ctr = (ctr & ~0xFFFFFFFF) | ((ctr + 1) & 0xFFFFFFFF)
        ks = _sz_aes_block(sched, ctr.to_bytes(16, 'big'))
        out += bytes(a ^ b for a, b in zip(c[i:i + 16], ks))
    pad = c + b'\x00' * ((16 - len(c) % 16) % 16)
    s = _sz_ghash(h, pad + _sz_struct.pack('>QQ', 0, len(c) * 8))
    calc = int.from_bytes(_sz_aes_block(sched, j0), 'big') ^ s
    if calc != int.from_bytes(tag, 'big'):
        return None
    return bytes(out)


# ---------------- 会话与签名请求 ----------------
def _sz_say(*parts):
    if SZ_DEBUG:
        print('影探4K·山楂：%s' % ' '.join(str(p) for p in parts))


def _sz_ensure():
    if _sz_state['sid'] and time.time() < _sz_state['exp']:
        return True
    with _sz_lock:
        if _sz_state['sid'] and time.time() < _sz_state['exp']:
            return True
        if not _sz_state['dev']:
            _sz_state['dev'] = _sz_secrets.token_hex(16)
        host = SZ_HOST_FIXED or SZ_HOST_DEFAULT
        d, pub = _sz_ec_keypair()
        body = json.dumps({
            'platform': 'android', 'version': SZ_APP_VERSION, 'device_id': _sz_state['dev'],
            'client_pub': base64.b64encode(pub).decode('ascii'),
            'device_brand': 'Xiaomi', 'device_manufacturer': 'Xiaomi', 'device_model': 'MI 8',
            'sig_src': 'java', 'so_version': 13,
        }, separators=(',', ':')).encode('utf-8')
        rsp = SESSION.post(host + '/api/v1/security/init', data=body,
                           headers={'User-Agent': SZ_UA, 'Content-Type': 'application/json'},
                           timeout=SZ_TIMEOUT)
        j = json.loads(rsp.content.decode('utf-8', 'ignore'))
        data = j.get('data') or {}
        sid = data.get('session_id') or ''
        pub_s = data.get('server_pub') or ''
        if not sid or not pub_s:
            return False
        peer = base64.b64decode(pub_s)
        if len(peer) != 65 or peer[0] != 4:
            return False
        secret = _sz_ecdh(d, peer)
        _sz_state['sid'] = sid
        _sz_state['sk'] = _sz_hkdf(secret, sid.encode(), b'bwv/apisec/ecdh-signkey/v1')
        _sz_state['bk'] = _sz_hkdf(secret, sid.encode(), b'bwv/apisec/ecdh-bodykey/v1')
        _sz_state['sched'] = _sz_aes_expand(_sz_state['bk'])
        ttl = int(data.get('expires_in') or 600)
        _sz_state['exp'] = time.time() + max(60, ttl - 60)
        _sz_say('握手成功 sid=%s...' % sid[:8])
        return True


def _sz_api(path, query='', method='GET', body=''):
    for attempt in (0, 1):
        if not (_sz_state['sid'] and time.time() < _sz_state['exp']):
            try:
                ok = _sz_ensure()
            except Exception:
                ok = False
            if not ok:
                return {}
        ts = str(int(time.time()))
        nonce = _sz_secrets.token_hex(16)
        raw = (body or '').encode('utf-8')
        bhash = _sz_hashlib.sha256(raw).hexdigest()
        q = ''
        if query:
            parts = [p for p in query.split('&') if p]
            parts.sort(key=lambda s: s.split('=')[0])
            q = '&'.join(parts)
        src = '\n'.join([method.upper(), path, q, bhash, ts, nonce,
                         _sz_state['dev'], _sz_state['sid'], SZ_APP_VERSION])
        sign = _sz_hmac.new(_sz_state['sk'], src.encode('utf-8'), _sz_hashlib.sha256).hexdigest()
        headers = {
            'User-Agent': SZ_UA, 'X-Session-Id': _sz_state['sid'], 'X-Device-Id': _sz_state['dev'],
            'X-Version-Code': SZ_VERSION_CODE, 'X-Device-Risk': SZ_DEVICE_RISK,
            'app-os': 'android', 'app-api-verify-sign': SZ_VERIFY_SIGN,
            'X-App-Version': SZ_APP_VERSION, 'X-Timestamp': ts, 'X-Nonce': nonce,
            'X-Sign': sign, 'X-Body-Sha256': bhash,
        }
        if raw:
            headers['Content-Type'] = 'application/json; charset=utf-8'
        host = SZ_HOST_FIXED or SZ_HOST_DEFAULT
        url = host + path + (('?' + q) if q else '')
        try:
            txt = SESSION.request(method, url, data=raw if raw else None,
                                  headers=headers, timeout=SZ_TIMEOUT).content.decode('utf-8', 'ignore')
            last = json.loads(txt)
            if not isinstance(last, dict):
                last = {}
        except Exception:
            if attempt == 0:
                _sz_state['exp'] = 0.0
                continue
            return last or {}
        code = last.get('code')
        msg = str(last.get('msg') or '')
        if attempt == 0 and ('频繁' in msg or 'rate' in msg.lower()):
            time.sleep(1.5)
            continue
        if code in (4600, 4601, 401) and attempt == 0:
            _sz_state['exp'] = 0.0
            continue
        if code == 4805 and attempt == 0:
            _sz_state['dev'] = _sz_secrets.token_hex(16)
            _sz_state['exp'] = 0.0
            continue
        data = last.get('data')
        if isinstance(data, dict) and data.get('enc') == 1 and data.get('payload'):
            try:
                blob = base64.b64decode(data['payload'])
                plain = _sz_aes_gcm_decrypt(_sz_state['sched'], blob[:12], blob[12:])
                if plain:
                    last['data'] = json.loads(plain.decode('utf-8', 'ignore'))
            except Exception:
                pass
        return last
    return {}


def _sz_warm():
    try:
        _sz_ensure()
    except Exception as e:
        _sz_say('预热失败', e)


def _sz_search(name):

    ent = _sz_search_cache.get(name)
    if ent and time.time() - ent[0] < 300:
        return ent[1]
    j = _sz_api('/api/v1/search', 'page=1&page_size=20&wd=%s' % _sz_quote(name, safe=''))
    hits = list(((j.get('data') or {}).get('hits')) or [])
    low = name.lower()
    hits.sort(key=lambda h: 0 if isinstance(h, dict) and low in str(h.get('vod_name') or '').lower() else 1)
    hits = [h for h in hits if isinstance(h, dict)]
    _sz_search_cache[name] = (time.time(), hits)
    while len(_sz_search_cache) > 100:
        _sz_search_cache.pop(next(iter(_sz_search_cache)))
    return hits


def _sz_detail_lines(mid):

    j = _sz_api('/api/v1/video/detail', 'id=' + _sz_quote(str(mid), safe=''))
    info = ((j.get('data') or {}).get('vod_info')) or {}
    out = []
    for line in info.get('vod_url_with_player') or []:
        code = (line.get('code') or '').strip()
        name = (line.get('name') or '').strip() or code
        if name.strip().lower() not in SZ_LINES:
            continue
        raw = (line.get('url') or '').strip()
        if not raw:
            continue
        eps, seen = [], set()
        for seg in raw.split('#'):
            seg = seg.strip()
            if not seg or '$' not in seg:
                continue
            ep, token = seg.split('$', 1)
            ep, token = ep.strip().replace('$', ' '), token.strip()
            if not ep or not token or token in seen:
                continue
            seen.add(token)
            eps.append('%s$%s|%s' % (ep, code, token))
        if eps:
            out.append((name.replace('$', ' ').replace('#', ' '), eps))
    return out


def _sz_lookup(name, year):
    cards = []
    for q in _htsz_queries(name):
        try:
            cards = _sz_search(q)
        except Exception as e:
            _sz_say('搜索出错', e)
            return 'retry', None
        if cards:
            break
    if not cards:
        _sz_say('「%s」搜索无结果' % name)
        return 'retry', None
    yq = _gl_year_of(year)
    cands = []
    for i, card in enumerate(cards[:30]):
        cname = text(card.get('vod_name'))
        cid = text(card.get('vod_id'))
        if not cname or not cid:
            continue
        tier = _htsz_tier(name, cname)
        if tier > 1:
            continue
        yc = _gl_year_of(card.get('vod_year'))
        if yq and yc and yq != yc:
            continue
        if tier == 1 and not (yq and yc):
            continue
        cands.append((tier, i, cid))
    cands.sort()
    _sz_say('「%s」候选 %d' % (name, len(cands)))
    if not cands:
        return 'miss', None
    got = None
    for tier, i, mid in cands[:4]:
        try:
            lines = _sz_detail_lines(mid)
        except Exception:
            got = 'retry'
            continue
        if lines:
            _sz_say('「%s」命中 %s' % (name, '/'.join(l[0] for l in lines)))
            return 'ok', lines
        got = 'retry'
    _sz_say('「%s」无白名单线路 %s' % (name, got or ''))
    return got or 'miss', None


def _sz_build(name, year):
    key = norm_key(name) + '|' + _gl_year_of(year)
    state, got = _sz_lookup(name, year)
    ttl = {'ok': SZ_TTL_OK, 'miss': SZ_TTL_MISS}.get(state, SZ_TTL_RETRY)
    with _sz_lock:
        _sz_cache[key] = (got, time.time() + ttl)
        while len(_sz_cache) > _GL_MAX_CACHE:
            _sz_cache.pop(next(iter(_sz_cache)))
    return got


def _sz_attach(vod):
    name = text(vod.get('vod_name'))
    if not name:
        return
    if SZ_TOKEN in str(vod.get('vod_play_url') or ''):
        return
    year = vod.get('vod_year')
    key = norm_key(name) + '|' + _gl_year_of(year)
    with _sz_lock:
        item = _sz_cache.get(key)
        if item and item[1] <= time.time():
            _sz_cache.pop(key, None)
            item = None
    got = item[0] if item else _sz_build(name, year)
    if not got:
        return None
    out = []
    for label, eps in got:
        play = '#'.join('%s$%s%s' % (e.split('$', 1)[0], SZ_TOKEN, e.split('$', 1)[1])
                        if '$' in e else e for e in eps)
        if play:
            out.append((label, play))
    return out or None


def _sz_b64json(s):
    raw = (s or '').replace('-', '+').replace('_', '/')
    raw += '=' * ((4 - len(raw) % 4) % 4)
    try:
        return json.loads(base64.b64decode(raw).decode('utf-8', 'ignore'))
    except Exception:
        return {}


def _sz_resolve(ticket):

    data = (_sz_b64json(ticket.split('.')[0]) or {}).get('data') or {}
    url = (data.get('url') or '').strip()
    api = (data.get('parse_api') or '').strip()
    api = api.replace('\\u00026', '&').replace('\u0002', '').replace('\\u0002', '')
    if not url:
        return '', ''
    cands = []
    if api:
        if api.startswith('/'):
            api = (SZ_HOST_FIXED or SZ_HOST_DEFAULT) + api
        if '{md5}' in api:
            cands.append(api.replace('{md5}', _sz_hashlib.md5(url.encode('utf-8')).hexdigest()))
            cands.append(api.replace('{md5}', _sz_quote(url, safe='')))
        else:
            cands.append(api + _sz_quote(url, safe=''))
    for target in cands:
        for _ in range(2):
            try:
                txt = SESSION.get(target, headers={'User-Agent': SZ_UA,
                                                   'Referer': 'https://www.google.com/'},
                                  timeout=10).content.decode('utf-8', 'ignore').strip()
            except Exception:
                continue
            if not txt:
                continue
            if txt.startswith('{'):
                try:
                    obj = json.loads(txt)
                    real = obj.get('url') or (obj.get('data') or {}).get('url') or ''
                    if isinstance(real, dict):
                        real = real.get('url') or ''
                    real = str(real).strip()
                    if real.startswith('http'):
                        return real, target
                except Exception:
                    pass
            elif txt.startswith('http'):
                return txt.split('\n')[0].strip(), target
    return '', cands[0] if cands else ''


def _sz_play(token):

    ent = _sz_play_cache.get(token)
    if ent and time.time() - ent[0] < 600 and str(ent[1]).startswith('http'):
        return {'parse': 0, 'url': ent[1], 'header': {'User-Agent': SZ_UA}}
    try:
        body = json.dumps({'token': token}, separators=(',', ':'))
        j = _sz_api('/api/v1/vod/ticket', '', 'POST', body)
        ticket = str(((j.get('data') or {}).get('ticket')) or '') if str(j.get('code')) == '1' else ''
    except Exception as e:
        _sz_say('取票出错', e)
        ticket = ''
    if ticket:
        real, fallback = _sz_resolve(ticket)
        if real.startswith('http'):
            _sz_play_cache[token] = (time.time(), real)
            while len(_sz_play_cache) > 200:
                _sz_play_cache.pop(next(iter(_sz_play_cache)))
            return {'parse': 0, 'url': real, 'header': {'User-Agent': SZ_UA}}
        if fallback.startswith('http'):
            return {'parse': 1, 'url': fallback, 'header': {'User-Agent': SZ_UA}}
    return {'parse': 0, 'url': '', 'msg': '山楂4K线路取流失败，请切换其他线路播放'}


# 【山楂全集直链预热 + 会话保活】
_sz_prewarm_pool = ThreadPoolExecutor(4)   
_sz_prewarm_done = {}                       
_SZ_PREWARM_TTL = 900                       
_SZ_PREWARM_MAX = 160                       
_sz_keepalive_started = False


def _sz_collect_tokens(vod):

    urls = text(vod.get('vod_play_url') or '')
    tokens, seen = [], set()
    for line in urls.split('$$$'):
        for ep in line.split('#'):
            if '$' not in ep:
                continue
            mark = ep.split('$', 1)[1]
            if not mark.startswith(SZ_TOKEN):
                continue
            t = mark[len(SZ_TOKEN):]
            t = t.split('|', 1)[1] if '|' in t else t
            if t and t not in seen:
                seen.add(t)
                tokens.append(t)
    return tokens


def _sz_prewarm_all(vid, vod):

    key = str(vid or '')
    now = time.time()
    with _sz_lock:
        if key and now - _sz_prewarm_done.get(key, 0) < _SZ_PREWARM_TTL:
            return
        _sz_prewarm_done[key] = now
        while len(_sz_prewarm_done) > 200:
            _sz_prewarm_done.pop(next(iter(_sz_prewarm_done)))
    tokens = _sz_collect_tokens(vod)[:_SZ_PREWARM_MAX]
    if not tokens:
        return

    try:
        _sz_ensure()
    except Exception:
        pass

    def _one(tok):
        try:
            _sz_play(tok)
        except Exception:
            pass

    for tok in tokens:
        try:
            _sz_prewarm_pool.submit(_one, tok)
        except Exception:
            break


def _sz_prewarm_async(vod):

    try:
        vid = str(vod.get('vod_id') or '')
        _sz_prewarm_all(vid, vod)
    except Exception:
        pass


def _sz_keepalive():

    while True:
        time.sleep(120)
        try:
            with _sz_lock:
                near_exp = (not _sz_state['sid']) or (_sz_state['exp'] - time.time() < 180)
            if near_exp:
                _sz_say('会话临近过期，后台提前重建')
                with _sz_lock:
                    _sz_state['exp'] = 0.0
                _sz_ensure()
        except Exception:
            pass


def _sz_start_keepalive():
    global _sz_keepalive_started
    if _sz_keepalive_started:
        return
    _sz_keepalive_started = True
    try:
        threading.Thread(target=_sz_keepalive, daemon=True).start()
    except Exception:
        pass


# ==========================================


def _htsz_extra_cfg(extend):
    try:
        if isinstance(extend, dict):
            return extend
        s = text(extend).strip()
        if s.startswith('{'):
            return object_of(s) or {}
    except Exception:
        pass
    return {}


# 【 多多 ZJ4K 线路】
import hashlib as _dd_hashlib
import secrets as _dd_secrets
import threading as _dd_threading
import urllib.parse as _dd_up

DD_HOST_DEFAULT = 'https://323433ssdfd.top'
DD_HOST = ''          
DD_X_CLIENT = '8f3d2a1c7b6e5d4c9a0b1f2e3d4c5b6a'
DD_WEB_SIGN = 'ddtvf65f3a83d6d9ad6f'
DD_SK = 'WEB-50a8e9c84a1dc05669a692ded99a2dac46527229e607a7be15db88dbc59059d1'
DD_FINGER = 'WF-2c064bc5b3400788f31b848849bc3a60f835423ba2dfe69d7ea93974c216e4f2'
DD_APP_ID = 'com.web.player'
DD_UA = ('Mozilla/5.0 (Linux; Android 11) AppleWebKit/537.36 '
         '(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36')
DD_TOKEN = '多多@'
DD_LINE_NAME = 'ZJ4K'          
DD_PLAY_FROM = 'zijianm3u8'    
DD_TTL_OK = 3600.0             
DD_TTL_MISS = 600.0            
DD_TTL_RETRY = 120.0           

_dd_sess = requests.Session()
_dd_sess.headers.update({
    'X-Client': DD_X_CLIENT,
    'web-sign': DD_WEB_SIGN,
    'User-Agent': DD_UA,
    'Accept': 'application/json',
})
_dd_cache = {}
_dd_lock = _dd_threading.Lock()


def _dd_say(tag, *rest):
    try:
        if globals().get('DD_DEBUG', False):
            print('[多多]', tag, ' '.join(str(x) for x in rest)[:160])
    except Exception:
        pass


def _dd_base():
    return (DD_HOST or DD_HOST_DEFAULT).rstrip('/')


def _dd_get(path, params=None, timeout=12):

    qs = ''
    if params:
        qs = '?' + '&'.join(
            '%s=%s' % (k, _dd_up.quote(str(v)))
            for k, v in params.items() if v is not None)
    url = _dd_base() + path + qs
    for attempt in (0, 1):
        try:
            j = _dd_sess.get(url, timeout=timeout).json()
            if isinstance(j, dict):
                return j
        except Exception:
            pass
        if attempt == 0:
            url = (url.replace('https://', 'http://', 1)
                  if url.startswith('https://')
                  else url.replace('http://', 'https://', 1))
    return {}


# ---------- protobuf 编解码 ----------

def _dd_pb_str(num, val):
    b = val.encode('utf-8') if isinstance(val, str) else val
    out = bytearray([(num << 3) | 2])
    n = len(b)
    while True:
        x = n & 0x7f
        n >>= 7
        out.append(x | 0x80 if n else x)
        if not n:
            break
    out += b
    return bytes(out)


def _dd_pb_varint(num, v):
    out = bytearray([num << 3])
    while True:
        x = v & 0x7f
        v >>= 7
        out.append(x | 0x80 if v else x)
        if not v:
            break
    return bytes(out)


def _dd_pb_parse(buf):

    res = {}
    i, ln = 0, len(buf)
    while i < ln:
        tag = buf[i]
        i += 1
        f, wt = tag >> 3, tag & 7
        if wt == 0:
            v, sh = 0, 0
            while i < ln:
                b = buf[i]
                i += 1
                v |= (b & 0x7f) << sh
                sh += 7
                if not b & 0x80:
                    break
            res[f] = ('varint', v)
        elif wt == 2:
            l, sh = 0, 0
            while i < ln:
                b = buf[i]
                i += 1
                l |= (b & 0x7f) << sh
                sh += 7
                if not b & 0x80:
                    break
            res[f] = ('bytes', buf[i:i + l])
            i += l
        else:
            break
    return res


def _dd_decode(token, play_from=DD_PLAY_FROM, retry=2):

    if not token:
        return 0, None, 'empty token'
    last = ''
    for _ in range(max(1, retry)):
        ts = str(int(time.time() * 1000))
        nonce = _dd_secrets.token_hex(16)
        s = ('finger=%s&id=%s&nonce=%s&sk=%s&time=%s&v=1'
             % (DD_FINGER, DD_APP_ID, nonce, DD_SK, ts))
        sign = _dd_hashlib.sha256(s.encode('utf-8')).hexdigest().upper()
        req = (_dd_pb_str(1, token) + _dd_pb_str(2, play_from)
               + _dd_pb_varint(3, int(ts)) + _dd_pb_str(4, nonce)
               + _dd_pb_str(5, sign) + _dd_pb_str(6, DD_APP_ID)
               + _dd_pb_varint(7, 1))
        try:
            r = _dd_sess.post(
                _dd_base() + '/api.php/web/decode/url', data=req,
                headers={'Content-Type': 'application/x-protobuf',
                         'Accept': 'application/x-protobuf'},
                timeout=12)
            f = _dd_pb_parse(r.content)
            code = f.get(1, ('varint', 0))[1]
            data = f.get(3)
            msg = f.get(2, ('bytes', b''))[1].decode('utf-8', 'ignore')
            if code == 1 and data:
                url = data[1].decode('utf-8', 'ignore')
                if url.startswith('http'):
                    return 1, url, msg
            last = msg or ('code=%s' % code)
        except Exception as e:
            last = str(e)[:60]
        time.sleep(0.3)
    return 0, None, last


# ---------- 业务：搜索 / 详情 / 挂载 ----------

def _dd_search(q):
    j = _dd_get('/api.php/web/search/index', {'wd': q, 'page': 1, 'limit': 15})
    return j.get('data') or []


def _dd_detail_line(vid):

    j = _dd_get('/api.php/web/vod/get_detail', {'vod_id': vid})
    data = j.get('data') or []
    if not data:
        return []
    it = data[0]
    froms = [x.strip() for x in str(it.get('vod_play_from') or '').split('$$$')]
    urls = [x.strip() for x in str(it.get('vod_play_url') or '').split('$$$')]
    for pf, pu in zip(froms, urls):
        if pf != DD_PLAY_FROM:
            continue
        eps = []
        for seg in pu.split('#'):
            if '$' not in seg:
                continue
            nm, tok = seg.split('$', 1)
            nm, tok = nm.strip(), tok.strip()
            if not nm or not tok:
                continue
            eps.append('%s$%s' % (nm, tok))
        if eps:
            return eps
    return []


def _dd_lookup(name, year):

    cards = []
    for q in _htsz_queries(name):
        try:
            cards = _dd_search(q)
        except Exception as e:
            _dd_say('搜索出错', e)
            return 'retry', None
        if cards:
            break
    if not cards:
        _dd_say('「%s」搜索无结果' % name)
        return 'retry', None
    yq = _gl_year_of(year)
    cands = []
    for i, card in enumerate(cards[:30]):
        cname = text(card.get('vod_name'))
        cid = text(card.get('vod_id'))
        if not cname or not cid:
            continue
        tier = _htsz_tier(name, cname)
        if tier > 1:
            continue
        yc = _gl_year_of(card.get('vod_year'))
        if yq and yc and yq != yc:
            continue
        if tier == 1 and not (yq and yc):
            continue
        cands.append((tier, i, cid))
    cands.sort()
    _dd_say('「%s」候选 %d' % (name, len(cands)))
    if not cands:
        return 'miss', None
    got = None
    for tier, i, vid in cands[:4]:
        try:
            eps = _dd_detail_line(vid)
        except Exception:
            got = 'retry'
            continue
        if eps:
            _dd_say('「%s」命中 ZJ4K %d集' % (name, len(eps)))
            return 'ok', [(DD_LINE_NAME, eps)]
        got = 'retry'
    _dd_say('「%s」无 ZJ4K 线路 %s' % (name, got or ''))
    return got or 'miss', None


def _dd_build(name, year):
    key = norm_key(name) + '|' + _gl_year_of(year)
    state, got = _dd_lookup(name, year)
    ttl = {'ok': DD_TTL_OK, 'miss': DD_TTL_MISS}.get(state, DD_TTL_RETRY)
    with _dd_lock:
        _dd_cache[key] = (got, time.time() + ttl)
        while len(_dd_cache) > _GL_MAX_CACHE:
            _dd_cache.pop(next(iter(_dd_cache)))
    return got


def _dd_attach(vod):

    name = text(vod.get('vod_name'))
    if not name:
        return
    if DD_TOKEN in str(vod.get('vod_play_url') or ''):
        return
    year = vod.get('vod_year')
    key = norm_key(name) + '|' + _gl_year_of(year)
    with _dd_lock:
        item = _dd_cache.get(key)
        if item and item[1] <= time.time():
            _dd_cache.pop(key, None)
            item = None
    got = item[0] if item else _dd_build(name, year)
    if not got:
        return None
    out = []
    for label, eps in got:
        play = '#'.join(
            e if '$' in e and e.split('$', 1)[1].startswith(DD_TOKEN)
            else '%s$%s%s' % (e.split('$', 1)[0], DD_TOKEN, e.split('$', 1)[1])
            if '$' in e else e for e in eps)
        if play:
            out.append((label, play))
    return out or None


def _dd_play(token):

    code, url, msg = _dd_decode(token, DD_PLAY_FROM)
    if code == 1 and url:
        return {'parse': 0, 'url': url, 'header': {'User-Agent': DD_UA}}
    return {'parse': 0, 'url': '',
            'msg': '多多·ZJ4K解析失败(%s)，请切换其他线路播放' % (msg or '未知')}




# 【4KAV 外挂线路】
import urllib.parse as _kav_up

KAV_TOKEN = '4KAV@'
KAV_LINE_NAME = '4KAV'
KAV_HOSTS = ('https://4k-av.com', 'https://www.4k-av.com')
KAV_TTL_OK = 1800
KAV_TTL_MISS = 600
KAV_TTL_RETRY = 120
KAV_MAX_CACHE = 300
KAV_UA = ('Mozilla/5.0 (iPhone; CPU iPhone OS 17_0_2 like Mac OS X) '
          'AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.8 Mobile/15E148 Safari/604.1')
KAV_HDRS = {
    'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
    'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8',
    'sec-ch-ua': '"Not/A)Brand";v="8", "Chromium";v="134", "Google Chrome";v="134"',
    'sec-ch-ua-platform': '"macOS"',
    'sec-fetch-dest': 'document',
    'sec-fetch-mode': 'navigate',
    'sec-fetch-site': 'same-origin',
    'upgrade-insecure-requests': '1',
    'user-agent': KAV_UA,
}
_kav_sess = requests.Session()
_kav_sess.headers.update(KAV_HDRS)
_kav_cache = {}
_kav_lock = threading.Lock()
_kav_m3u8s = {}          
_kav_order = []          


def _kav_say(tag, *rest):
    try:
        if globals().get('KAV_DEBUG', False):
            print('[4KAV][%s]' % tag, *rest)
    except Exception:
        pass


def _kav_get(path, timeout=8):

    path = str(path or '').strip()
    if not path:
        return ''
    if path.startswith(('http://', 'https://')):
        try:
            r = _kav_sess.get(path, timeout=timeout)
            return r.text if r.status_code == 200 else ''
        except Exception as e:
            _kav_say('请求出错', e)
            return ''
    tail = path.lstrip('/')
    for host in KAV_HOSTS:
        try:
            r = _kav_sess.get(host.rstrip('/') + '/' + tail, timeout=timeout)
            if r.status_code == 200 and len(r.text) > 200:
                return r.text
        except Exception:
            continue
    return ''


_KAV_HREF_RE = re.compile(
    r'<a[^>]+href="((?:https?://(?:www\.)?4k-av\.com)?/(?:en/)?(?:tv|movie)/[^"\s#<>]+)"([^>]*)>(.*?)</a>',
    16 | 2)


def _kav_norm_path(u):

    u = str(u or '').strip()
    u = re.sub(r'^https?://(?:www\.)?4k-av\.com', '', u, flags=2)
    u = re.sub(r'^/en(?=/)', '', u, flags=2)
    return u


def _kav_clean(name):

    t = str(name or '')
    t = re.sub(r'\s*第\d+季第\d+集.*$', '', t)
    t = re.sub(r'\s*第\d+集.*$', '', t)
    t = re.sub(r'\s*[Ss]\d+[Ee]\d+.*$', '', t)
    t = re.sub(r'\s+[Ee][Pp]\d+.*$', '', t)
    t = re.sub(r'\s*Complete\s*$', '', t)
    return t.strip()


def _kav_ep_num(text_or_path):

    t = str(text_or_path or '').strip()
    if re.fullmatch(r'\d{1,3}', t):
        return int(t)
    for pat in (r'第\s*(\d+)\s*季第\s*(\d+)\s*集', r'[Ss]\d+[Ee](\d+)',
                r'第\s*(\d+)\s*集', r'[Ee][Pp]0*(\d+)', r'-ep0*(\d+)'):
        m = re.search(pat, t)
        if m:
            return int(m.group(m.lastindex))
    return 0


def _kav_items(html):

    out = []
    seen = set()
    for m in _KAV_HREF_RE.finditer(html):
        path = _kav_norm_path(m.group(1))
        if not path or path in seen:
            continue
        attrs, inner = m.group(2), m.group(3)
        tm = re.search(r'title="([^"]+)"', attrs)
        name = text(tm.group(1)) if tm else ''
        if not name:
            name = text(re.sub(r'<[^>]+>', ' ', inner))
        if not name:
            ctx = html[max(0, m.start() - 600): m.end() + 900]
            im = re.search(r'<img[^>]+alt="([^"]+)"', ctx)
            name = text(im.group(1)) if im else ''
        if not name:
            continue
        seen.add(path)
        fwd = html[m.end(): m.end() + 700]
        rm = re.search(r'<label[^>]*title="分辨率"[^>]*>([^<]*)<', fwd)
        ym = re.search(r'<label[^>]*title="年份"[^>]*>([^<]*)<', fwd)
        pic = ''
        pm = re.search(r'<img[^>]+(?:data-src|data-original|src)="([^"]+)"', inner) or \
            re.search(r'<img[^>]+(?:data-src|data-original|src)="([^"]+)"', fwd)
        if pm:
            pic = pm.group(1)
            if pic and not pic.startswith('http'):
                pic = KAV_HOSTS[0] + pic
        out.append({
            'vod_id': path,
            'vod_name': name,
            'vod_pic': pic,
            'vod_remarks': text(rm.group(1)) if rm else '',
            'vod_year': text(ym.group(1)) if ym else '',
        })
    return out


def _kav_search(q):

    html = _kav_get('/s?u=' + _kav_up.quote(str(q), safe=''))
    items = _kav_items(html) if html else []
    if items:
        return items
    kw = str(q).lower()
    results = {}

    def _grab(tid):
        try:
            h = _kav_get(tid)
            lst = _kav_items(h) if h else []
            results[tid] = [it for it in lst
                            if kw in str(it.get('vod_name') or '').lower()
                            or kw in str(it.get('vod_id') or '').lower()]
        except Exception:
            results[tid] = []

    ths = [threading.Thread(target=_grab, args=(t,), daemon=True)
           for t in ('/movie/', '/tv/')]
    for t in ths:
        t.start()
    for t in ths:
        t.join(9)
    return list(results.get('/movie/', [])) + list(results.get('/tv/', []))


def _kav_cache_m3u8(path, url):
    if not url or path in _kav_m3u8s:
        return
    _kav_m3u8s[path] = url
    _kav_order.append(path)
    while len(_kav_order) > 100:
        old = _kav_order.pop(0)
        _kav_m3u8s.pop(old, None)


def _kav_direct(html, base_url):

    win = re.search(r'id="MainContent_videowindow".{0,6000}', html, 16)
    seg = win.group(0) if win else html
    src = ''
    for pat in (r'<source[^>]+src="([^"]+)"', r'<video[^>]+src="([^"]+)"'):
        m = re.search(pat, seg, 2) or re.search(pat, html, 2)
        if m and m.group(1).strip():
            src = m.group(1).strip()
            break
    if not src:
        m = re.search(r'(https?://[^\s"\'<>\\]+\.m3u8[^\s"\'<>\\]*)', html, 2) or \
            re.search(r'src="([^"]+\.m3u8[^"]*)"', html, 2) or \
            re.search(r"['\"]([^'\"]+\.m3u8[^'\"]*)['\"]", html)
        if m:
            src = m.group(1).strip()
    if not src:
        return ''
    if src.startswith(('http://', 'https://')):
        return src
    try:
        return _kav_up.urljoin(base_url, src)
    except Exception:
        return base_url.rstrip('/') + '/' + src.lstrip('/')


def _kav_episode_page(path):

    hit = _kav_m3u8s.get(path)
    if hit:
        return hit
    html = _kav_get(path)
    if not html:
        return ''
    url = _kav_direct(html, KAV_HOSTS[0].rstrip('/') + '/' + str(path).lstrip('/'))
    if url:
        _kav_cache_m3u8(path, url)
    return url


def _kav_detail(path):

    path = _kav_norm_path(path)
    html = _kav_get(path)
    if not html:
        return []

    _kav_cache_m3u8(path, _kav_direct(
        html, KAV_HOSTS[0].rstrip('/') + '/' + str(path).lstrip('/')))
    cur_num = _kav_ep_num(path)
    items = {}
    if 'rtlist' in html:
        seg = html.split('rtlist', 1)[1]
        end = seg.find('</ul>')
        seg = seg[:end] if end >= 0 else seg[:20000]

        for li in re.finditer(r'<li[^>]*>(.*?)</li>', seg, 16):
            body = li.group(1)
            sm = re.search(r'<span[^>]*>([^<]+)</span>', body)
            am = re.search(r'<a[^>]+href="([^"#]+)"', body)
            label = text(sm.group(1)) if sm else ''
            num = _kav_ep_num(label) or _kav_ep_num(am.group(1) if am else '')
            if num < 1:
                continue
            if am:
                href = _kav_norm_path(am.group(1).strip())
                if href.startswith('/'):
                    items[num] = href
            elif num == cur_num or cur_num == 0:

                items[num] = path
        if not items:

            for m in re.finditer(r'<a[^>]+href="([^"#]+)"[^>]*>(.*?)</a>', seg, 16):
                href = _kav_norm_path(m.group(1).strip())
                label = text(re.sub(r'<[^>]+>', ' ', m.group(2)))
                num = _kav_ep_num(label) or _kav_ep_num(href)
                if num >= 1 and (href.startswith('/tv') or href.startswith('/movie')):
                    items[num] = href
    if cur_num >= 1 and cur_num not in items:
        items[cur_num] = path
    if not items:
        return ['正片$%s' % path]
    return ['%s$%s' % ('第%02d集' % num if num else '正片', items[num])
            for num in sorted(items)]


def _kav_lookup(name, year):

    cards = []
    for q in _htsz_queries(name):
        try:
            cards = _kav_search(q)
        except Exception as e:
            _kav_say('搜索出错', e)
            return 'retry', None
        if cards:
            break
    if not cards:
        _kav_say('「%s」搜索无结果' % name)
        return 'retry', None
    yq = _gl_year_of(year)
    groups = {}
    for card in cards[:60]:
        raw = text(card.get('vod_name'))
        cid = text(card.get('vod_id'))
        if not raw or not cid:
            continue
        cname = _kav_clean(raw) or raw
        tier = _htsz_tier(name, cname)
        if tier > 1:
            continue
        yc = _gl_year_of(card.get('vod_year'))
        if yq and yc and yq != yc:
            continue
        if tier == 1 and not (yq and yc):
            continue
        g = groups.setdefault(cname, {'tier': tier, 'eps': {}})
        if tier < g['tier']:
            g['tier'] = tier
        num = _kav_ep_num(raw) or _kav_ep_num(cid)
        g['eps'][num] = cid
    if not groups:
        _kav_say('「%s」候选 0' % name)
        return 'miss', None
    best = sorted(groups.items(),
                  key=lambda kv: (-len(kv[1]['eps']), kv[1]['tier'], kv[0]))[0]
    eps_map = dict(best[1]['eps'])
    _kav_say('「%s」候选分组 %d，搜索命中 %d集' % (name, len(groups), len(eps_map)))

    try:
        det = _kav_detail(best[1]['eps'][min(best[1]['eps'])])
        for e in det:
            lbl, href = e.split('$', 1)
            num = _kav_ep_num(lbl) or _kav_ep_num(href)
            if num >= 1:
                eps_map[num] = href
            elif not eps_map:
                eps_map[0] = href
    except Exception:
        pass
    if not eps_map:
        return 'retry', None
    eps = ['%s$%s' % ('第%02d集' % num if num else '正片', eps_map[num])
           for num in sorted(eps_map)]
    return 'ok', [(KAV_LINE_NAME, eps)]


def _kav_build(name, year):
    key = norm_key(name) + '|' + _gl_year_of(year)
    state, got = _kav_lookup(name, year)
    ttl = {'ok': KAV_TTL_OK, 'miss': KAV_TTL_MISS}.get(state, KAV_TTL_RETRY)
    with _kav_lock:
        _kav_cache[key] = (got, time.time() + ttl)
        while len(_kav_cache) > KAV_MAX_CACHE:
            _kav_cache.pop(next(iter(_kav_cache)))
    return got


def _kav_attach(vod):

    name = text(vod.get('vod_name'))
    if not name:
        return
    if KAV_TOKEN in str(vod.get('vod_play_url') or ''):
        return
    year = vod.get('vod_year')
    key = norm_key(name) + '|' + _gl_year_of(year)
    with _kav_lock:
        item = _kav_cache.get(key)
        if item and item[1] <= time.time():
            _kav_cache.pop(key, None)
            item = None
    got = item[0] if item else _kav_build(name, year)
    if not got:
        return None
    out = []
    for label, eps in got:
        play = '#'.join(
            e if '$' in e and e.split('$', 1)[1].startswith(KAV_TOKEN)
            else '%s$%s%s' % (e.split('$', 1)[0], KAV_TOKEN, e.split('$', 1)[1])
            if '$' in e else e for e in eps)
        if play:
            out.append((label, play))
    return out or None


def _kav_play(token):

    path = _kav_norm_path(token)
    headers = {
        'origin': KAV_HOSTS[0],
        'referer': KAV_HOSTS[0] + '/',
        'sec-ch-ua-platform': '"macOS"',
        'user-agent': KAV_UA,
    }
    url = _kav_episode_page(path) if path else ''
    if url:
        return {'parse': 0, 'url': url, 'header': headers}
    full = path if path.startswith(('http://', 'https://')) \
        else KAV_HOSTS[0] + '/' + path.lstrip('/')
    return {'parse': 1, 'url': full, 'header': headers}




# 【看剧AI 专享4K-Y / 华谊 蓝光4K / 橘汁视频 自建4K-3】
import hmac as _kj_hmac
import hashlib as _kj_hashlib
import os as _kj_os
import urllib.parse as _kj_uparse

try:
    import urllib3 as _kj_urllib3
    _kj_urllib3.disable_warnings(_kj_urllib3.exceptions.InsecureRequestWarning)
except Exception:
    pass

# ---------------------------------------------------------------- 看剧AI
KJ_TOKEN = '看剧@'
KJ_HOST = 'https://kanju26.com'
KJ_SECRET_FALLBACK = '557d0e4ae929f438da6bd84412374e6086b8af09b3fed54bf22601d5bf8c54a0'
KJ_UA = ('Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 '
         '(KHTML, like Gecko) Chrome/126.0.0.0 Mobile Safari/537.36')
KJ_CLIENT_HEADERS = {
    'x-ai-movie-client-name': 'dianyingtiantang-frontend',
    'x-ai-movie-client-version': '1.0.0',
    'x-ai-movie-build-version': 'dianyingtiantang-v2026.11.12.3-worker-flag-fix-46f791897b69-web',
    'x-ai-movie-protocol-version': '2026-07-05.library-v2.playback-v1',
}
KJ_TTL_OK = 600
KJ_TTL_MISS = 180
KJ_TTL_RETRY = 150
KJ_TIMEOUT = 12
KJ_DEBUG = False

KJ_STRICT_PLAYABLE = True
KJ_LOGIN_ACCOUNT = 'qq6297014'
KJ_LOGIN_PASSWORD = '12345678'
KJ_LOGIN_TTL = 12 * 3600

_kj_lock = _ht_threading.Lock()
_kj_state = {'secret': KJ_SECRET_FALLBACK, 'refreshed_at': 0.0,
             'login_at': 0.0, 'login_fail_at': 0.0}
_kj_cache = {}

_kj_pool = ThreadPoolExecutor(1)


def _kj_say(*parts):
    if KJ_DEBUG:
        print('小影4K·看剧：%s' % ' '.join(str(p) for p in parts))


def _kj_text(value):
    return '' if value is None else str(value).strip()


def _kj_sign(method, path_query):
    ts = str(int(time.time() * 1000))
    nonce = _kj_os.urandom(16).hex()
    msg = '%s\n%s\n%s\n%s' % (method, path_query, ts, nonce)
    sig = _kj_hmac.new(_kj_state['secret'].encode('utf-8'), msg.encode('utf-8'),
                       _kj_hashlib.sha256).hexdigest()
    headers = dict(KJ_CLIENT_HEADERS)
    headers.update({
        'x-ai-movie-timestamp': ts,
        'x-ai-movie-nonce': nonce,
        'x-ai-movie-signature': sig,
        'Accept': 'application/json',
        'Origin': KJ_HOST,
        'Referer': KJ_HOST + '/',
        'User-Agent': KJ_UA,
    })
    return headers


def _kj_open(method, path, params=None, body=None, timeout=20):
    if params:
        query = _kj_uparse.urlencode({k: v for k, v in params.items() if v is not None})
        path_query = path + '?' + query
    else:
        path_query = path
    payload = json.dumps(body, ensure_ascii=False).encode('utf-8') if body is not None else None
    headers = _kj_sign(method, path_query)
    if payload is not None:
        headers['Content-Type'] = 'application/json'
    try:
        rsp = SESSION.request(method, KJ_HOST + path_query, data=payload,
                              headers=headers, timeout=timeout, verify=False)
        return rsp.status_code, rsp.text
    except Exception:
        return 0, ''


def _kj_refresh_secret():

    if time.time() - _kj_state['refreshed_at'] < 60:
        return False
    _kj_state['refreshed_at'] = time.time()
    try:
        html = SESSION.get(KJ_HOST + '/', headers={'User-Agent': KJ_UA},
                           timeout=15, verify=False).text
    except Exception:
        return False
    for path in dict.fromkeys(re.findall(
            r'(?:src|href)="(/assets/[A-Za-z0-9_.\-]+\.js)"', html)):
        try:
            js = SESSION.get(KJ_HOST + path, headers={'User-Agent': KJ_UA},
                             timeout=20, verify=False).text
        except Exception:
            continue
        m = re.search(r'["\']([0-9a-f]{64})["\']\s*\.trim\(\)', js) or re.search(r'([0-9a-f]{64})', js)
        if m:
            _kj_state['secret'] = m.group(1)
            _kj_say('签名密钥已更新')
            return True
    return False


def _kj_api(path, params=None, method='GET', body=None, timeout=20):
    code, raw = _kj_open(method, path, params, body, timeout)
    if code == 0 or code >= 500:
        time.sleep(0.3)
        code, raw = _kj_open(method, path, params, body, timeout)
    if code in (401, 403) and 'signature' in raw.lower():
        if _kj_refresh_secret():
            code, raw = _kj_open(method, path, params, body, timeout)
    if code >= 400 or code == 0:
        return {}
    try:
        data = json.loads(raw)
    except Exception:
        return {}
    return data if isinstance(data, dict) else {}


def _kj_login(force=False):

    now = time.time()
    if not force:
        if _kj_state.get('login_at') and now - _kj_state['login_at'] < KJ_LOGIN_TTL:
            return True
    elif _kj_state.get('login_at') and now - _kj_state['login_at'] < 60:
        return True
    if now - _kj_state.get('login_fail_at', 0.0) < 300:
        return False
    try:
        code, raw = _kj_open('POST', '/v1/users/password/login',
                             body={'account': KJ_LOGIN_ACCOUNT,
                                   'password': KJ_LOGIN_PASSWORD}, timeout=20)
    except Exception:
        code, raw = 0, ''
    if code in (200, 201) and 'user.session' in raw:
        _kj_state['login_at'] = now
        _kj_state['login_fail_at'] = 0.0
        _kj_say('看剧站内登录成功')
        return True
    _kj_state['login_fail_at'] = now
    _kj_say('看剧站内登录失败', code, raw[:150])
    return False


def _kj_b64e(obj):
    raw = json.dumps(obj, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    return 'kj26:' + base64.urlsafe_b64encode(raw).decode('utf-8').rstrip('=')


def _kj_b64d(value):
    raw = value[5:] if value.startswith('kj26:') else value
    raw += '=' * (-len(raw) % 4)
    return json.loads(base64.urlsafe_b64decode(raw.encode('utf-8')).decode('utf-8'))


def _kj_search(name):
    data = _kj_api('/v1/browse/catalog',
                   {'q': name, 'page': '1', 'limit': '20'}, timeout=25)
    out = []
    for card in data.get('cards') or []:
        if not isinstance(card, dict):
            continue
        cid = _kj_text(card.get('id'))
        title = _kj_text(card.get('title')) or _kj_text(card.get('normalized_title'))
        if cid and title and not card.get('is_adult'):
            out.append({'id': cid, 'name': title, 'year': _kj_text(card.get('year'))})
    return out


def _kj_episodes(cid):
    detail = _kj_api('/v1/catalog/' + _kj_uparse.quote(str(cid)), timeout=25)
    if not detail:
        return []
    eps = list(detail.get('episodes') or [])
    pg = detail.get('episode_pagination') or {}
    offset, guard = len(eps), 0
    while pg.get('has_more') and guard < 20:
        guard += 1
        d = _kj_api('/v1/catalog/%s/episodes' % _kj_uparse.quote(str(cid)),
                    {'offset': str(offset), 'limit': '48'}, timeout=25)
        batch = d.get('episodes') or []
        if not batch:
            break
        eps.extend(batch)
        offset += len(batch)
        pg = d.get('episode_pagination') or {}
    return [e for e in eps if _kj_text(e.get('token'))]


def _kj_pick_lines(lines):

    picked, seen = [], set()
    for line in lines or []:
        if not isinstance(line, dict):
            continue
        label = _kj_text(line.get('display_label')) or _kj_text(line.get('label'))
        lid = _kj_text(line.get('playback_source_id')) or _kj_text(line.get('id'))
        if not lid or lid in seen:
            continue
        if '专享' not in label or '4K' not in label.upper():
            continue
        seen.add(lid)
        picked.append((label, lid))
    return picked


def _kj_detail(cid):

    eps = _kj_episodes(cid)
    if not eps:
        return [], []
    tok = _kj_text(eps[0].get('token'))
    lines = []
    for hint in ('yjplayer', 'yjapi', 'yjm3u8', ''):
        probe = _kj_api('/v1/playback/resolve/' + _kj_uparse.quote(tok),
                        {'line': hint} if hint else None, timeout=10)
        lines = probe.get('line_options') or []
        if lines:
            break
    return eps, _kj_pick_lines(lines)


def _kj_line_playable(eps, lid):

    if not eps:
        return False
    _kj_login()
    tok = _kj_text(eps[0].get('token'))
    if not tok:
        return False
    data = _kj_api('/v1/playback/resolve/' + _kj_uparse.quote(tok),
                   {'line': lid} if lid else None, timeout=30)
    for opt in data.get('line_options') or []:
        if lid and _kj_text(opt.get('playback_source_id')) != lid:
            continue
        url = _kj_text(opt.get('url'))
        if url.startswith('http'):
            return True
        ticket = _kj_text(opt.get('resolve_ticket')) or (
            url[10:].strip() if url.startswith('resolve://') else '')
        if ticket:
            code2, raw = _kj_open('POST', '/v1/playback/resolve-line',
                                  params={'view': 'compact'}, body={'ticket': ticket},
                                  timeout=30)
            if code2 and code2 < 400:
                try:
                    line = (json.loads(raw) or {}).get('line') or {}
                    if _kj_text(line.get('url')).startswith('http'):
                        return True
                except Exception:
                    pass
        return False
    return False


def _kj_lookup(name, year):
    cards = []
    for q in _htsz_queries(name):
        try:
            cards = _kj_search(q)
        except Exception as e:
            _kj_say('搜索出错', e)
            return 'retry', None
        if cards:
            break
    if not cards:
        _kj_say('「%s」搜索无结果' % name)
        return 'retry', None
    yq = _gl_year_of(year)
    cands = []
    for i, card in enumerate(cards[:30]):
        cname, cid = text(card.get('name')), text(card.get('id'))
        if not cname or not cid:
            continue
        tier = _htsz_tier(name, cname)
        if tier > 1:
            continue
        yc = _gl_year_of(card.get('year'))
        if yq and yc and yq != yc:
            continue
        if tier == 1 and not (yq and yc):
            continue
        cands.append((tier, i, cid))
    cands.sort()
    _kj_say('「%s」候选 %d' % (name, len(cands)))
    if not cands:
        return 'miss', None
    got = None
    for tier, i, cid in cands[:4]:
        try:
            eps, lines = _kj_detail(cid)
        except Exception:
            got = 'retry'
            continue
        if lines:
            if KJ_STRICT_PLAYABLE:
                lines = [(l, i) for (l, i) in lines if _kj_line_playable(eps, i)]
                if not lines:
                    _kj_say('「%s」专享线路需登录/换不出直链，跳过' % name)
                    got = 'retry'
                    continue
            _kj_say('「%s」命中 %d 条专享线路' % (name, len(lines)))
            built = []
            for idx, ep in enumerate(eps):
                ep_name = (_kj_text(ep.get('title')) or _kj_text(ep.get('display_name'))
                           or ('第%s集' % ep.get('number') if ep.get('number')
                               else '第%d集' % (idx + 1)))
                tok = _kj_text(ep.get('token'))
                num = ep.get('number') or (idx + 1)
                built.append((ep_name, tok, num))
            got = [('专享4K-Y' if i == 0 else '专享4K-Y·%d' % (i + 1), lid, built)
                   for (_label, lid) in lines]
            return 'ok', got
        got = 'retry'
    _kj_say('「%s」无专享4K线路 %s' % (name, got or ''))
    return got or 'miss', None


def _kj_build(name, year):
    key = norm_key(name) + '|' + _gl_year_of(year)
    state, got = _kj_lookup(name, year)
    ttl = {'ok': KJ_TTL_OK, 'miss': KJ_TTL_MISS}.get(state, KJ_TTL_RETRY)
    with _kj_lock:
        _kj_cache[key] = (got, time.time() + ttl)
        while len(_kj_cache) > _GL_MAX_CACHE:
            _kj_cache.pop(next(iter(_kj_cache)))
    return got


def _kj_attach(vod):
    name = text(vod.get('vod_name'))
    if not name:
        return
    if KJ_TOKEN in str(vod.get('vod_play_url') or ''):
        return
    year = vod.get('vod_year')
    key = norm_key(name) + '|' + _gl_year_of(year)
    with _kj_lock:
        item = _kj_cache.get(key)
        if item and item[1] <= time.time():
            _kj_cache.pop(key, None)
            item = None
    got = item[0] if item else _kj_build(name, year)
    if not got:
        return None
    out = []
    for idx, (label, lid, eps) in enumerate(got):
        disp = label if idx == 0 else '%s·%d' % (label, idx + 1)
        entries = ['%s$%s%s' % (ep_name, KJ_TOKEN, _kj_b64e(
            {'t': tok, 'n': num, 'l': lid})) for ep_name, tok, num in eps]
        play = '#'.join(entries)
        if play:
            out.append((disp, play))
    return out or None


def _kj_play(code):

    headers = {'User-Agent': KJ_UA}
    try:
        payload = _kj_b64d(code)
    except Exception:
        return '', headers
    token = _kj_text(payload.get('t'))
    lid = _kj_text(payload.get('l'))
    if not token:
        return '', headers
    _kj_login()
    for attempt in (0, 1):
        data = _kj_api('/v1/playback/resolve/' + _kj_uparse.quote(token),
                       {'line': lid} if lid else None, timeout=40)
        options = data.get('line_options') or []
        target = None
        for opt in options:
            if lid and _kj_text(opt.get('playback_source_id')) == lid:
                target = opt
                break
        if target is None:
            for opt in options:
                lbl = (_kj_text(opt.get('display_label'))
                       or _kj_text(opt.get('label'))).upper()
                if '专享' in lbl and '4K' in lbl:
                    target = opt
                    break
        if target is None and options:
            target = options[0]
        if not target:
            break
        url = _kj_text(target.get('url'))
        if url.startswith('http'):
            return url, headers
        ticket = _kj_text(target.get('resolve_ticket'))
        if not ticket and url.startswith('resolve://'):
            ticket = url[10:].strip()
        if ticket:
            code2, raw = _kj_open('POST', '/v1/playback/resolve-line',
                                  params={'view': 'compact'},
                                  body={'ticket': ticket}, timeout=30)
            if code2 and code2 < 400:
                try:
                    line = (json.loads(raw) or {}).get('line') or {}
                    got = _kj_text(line.get('url'))
                    if got.startswith('http'):
                        return got, headers
                except Exception:
                    pass

        if attempt == 0 and not _kj_login(force=True):
            break
    return '', headers


# ---------------------------------------------------------------- 华谊（蓝光4K）
HY_TOKEN = '华谊@'
HY_CONFIG_URLS = (
    'https://1851089669.cdn.123clouddisk.com/1851089669/44107727',
    'https://az1-1358827124.cos.ap-shanghai.myqcloud.com/az1.txt',
    'https://vip.123pan.cn/1851089669/oss/az4.txt',
)
HY_HOST_DEFAULT = 'http://43.240.158.154:18004'
HY_PKG = 'com.lxf.sncgtzxyx'          
HY_VNAME = '6.0.0.1'
HY_APPNAME = '华谊'
HY_TTL_OK = 600
HY_TTL_MISS = 180
HY_TTL_RETRY = 150
HY_TIMEOUT = 12
HY_DEBUG = False

_hy_lock = _ht_threading.Lock()
_hy_state = {'host': '', 'dynkey': '', 'ready': False}
_hy_cache = {}
_hy_pool = ThreadPoolExecutor(1)


def _hy_say(*parts):
    if HY_DEBUG:
        print('小影4K·华谊：%s' % ' '.join(str(p) for p in parts))


def _hy_device():
    uid = _ht_uuid.uuid4().hex.upper()
    return {
        'country': 'CN', 'vName': HY_VNAME, 'cpuId': 'MT6893Z%2FCZA', 'young': 0,
        'facturer': 'Xiaomi', 'pkg': HY_PKG, 'uuid': uid,
        'resolution': '1080x2272', 'mac': '02%3A00%3A00%3A00%3A00%3A00', 'abid': '397',
        'model': 'M2012K11AC', 'plat': 'android', 'udid': uid, 'dpi': '440', 'net': '1',
        'lang': 'zh', 'brand': 'Xiaomi', 'density': '2.75', 'appName': HY_APPNAME,
        'cpu': 'arm64-v8a', 'chid': '10000', 'carrier': '%E8%81%94%E9%80%9A',
        '_vOsCode': 33, 'vOs': '13', 'v': 1, 'tenantId': '',
        'vApp': HY_VNAME.replace('.', ''), 'device': 0, 'androidID': 'a1b2c3d4e5f67890',
    }


def _hy_pub_headers():
    ts = int(time.time() * 1000)
    random_str = _ht_random_str(16)
    device = _hy_device()
    device['sig'] = _ht_rsa_enc(str(ts) + random_str + device.get('vApp') or '6001',
                                _hy_state.get('dynkey') or HT_PUBKEY)
    device['random_str'] = random_str
    device['timestamp'] = ts
    sig23 = _ht_aes_ecb_enc(str(ts) + random_str, HT_DATA_IV)
    device['sig2'] = sig23[:8]
    device['sig3'] = sig23[8:]
    params = _ht_aes_cbc_hex(json.dumps(device, ensure_ascii=False, separators=(',', ':')),
                             HT_COMMON_KEY)
    return {
        'User-Agent': 'okhttp/3.12.1', 'Accept': 'application/x-protobuf',
        'Content-Type': 'application/x-protobuf',
        'publicParams': json.dumps({'paramsData': params}, ensure_ascii=False,
                                   separators=(',', ':')),
    }


def _hy_raw_post(path, body):

    if not _hy_state['host']:
        _hy_resolve_host()
    rsp = SESSION.post(_hy_state['host'] + path, data=body,
                       headers=_hy_pub_headers(), timeout=HY_TIMEOUT, verify=False)
    rsp.raise_for_status()
    return rsp.content


def _hy_post(path, body):
    if not _hy_ready():
        raise RuntimeError('华谊接口未就绪')
    return _hy_raw_post(path, body)


def _hy_load_dynkey():
    ts = int(time.time() * 1000)
    random_str = _ht_random_str(16)
    sign = _ht_rsa_enc(str(ts) + random_str, HT_PUBKEY)
    body = b''.join([
        _ht_pb_int(1, ts), _ht_pb_bytes(2, sign), _ht_pb_bytes(3, _ht_random_str(16)),
        _ht_pb_bytes(4, random_str), _ht_pb_bytes(5, _ht_random_str(16)),
    ])
    f = _ht_pb_parse(_ht_first(_ht_pb_parse(
        _hy_raw_post('/api/v5/find/app/zone', body)), 3, b''))
    dynkey = ''.join(_ht_text(_ht_first(f, n)) for n in (2, 3, 4, 5))
    if dynkey:
        _hy_state['dynkey'] = dynkey
        _hy_say('动态密钥已更新')


def _hy_resolve_host():
    with _hy_lock:
        if _hy_state['ready']:
            return _hy_state['host']
        _hy_state['ready'] = True
    host = ''
    for u in HY_CONFIG_URLS:
        try:
            j = SESSION.get(u, timeout=8, verify=False).json()
            host = text(j.get('domain')).strip().rstrip('/')
            if host:
                break
        except Exception as e:
            _hy_say('域名发现失败', u, e)
    if not host:
        host = HY_HOST_DEFAULT
    with _hy_lock:
        _hy_state['host'] = host
    _hy_say('API host:', host)
    return host


def _hy_warm():
    try:
        _hy_resolve_host()
        _hy_load_dynkey()
    except Exception as e:
        _hy_say('预热失败', e)


def _hy_ready():
    if not _hy_state['host']:
        _hy_resolve_host()
    if not _hy_state['dynkey']:
        try:
            _hy_load_dynkey()
        except Exception as e:
            _hy_say('动态密钥加载失败', e)
    return bool(_hy_state['host'])


def _hy_search(name):
    raw = _hy_post('/api/proto/v5/drama/search',
                   _ht_secure_body({'searchKeys': name, 'page': '1', 'pagesize': '21'}))
    page = _ht_pb_parse(_ht_first(_ht_pb_parse(raw), 3, b''))
    out = []
    for item in page.get(1, []):
        if not isinstance(item, bytes):
            continue
        f = _ht_pb_parse(item)
        out.append({'id': str(_ht_first(f, 3, 0)), 'name': _ht_text(_ht_first(f, 5)),
                    'year': str(_ht_first(f, 14, ''))})
    return out


def _hy_detail_eps(mid):

    raw = _hy_post('/api/proto/v5/drama/getDetail', _ht_secure_body({'id': str(mid)}))
    f = _ht_pb_parse(_ht_first(_ht_pb_parse(raw), 3, b''))
    groups = {}
    for item in f.get(29, []):
        vf = _ht_pb_parse(item)
        title = _ht_text(_ht_first(vf, 2)) or '播放'
        path = _ht_text(_ht_first(vf, 4))
        source = _ht_text(_ht_first(vf, 9))
        quality = _ht_text(_ht_first(vf, 10)) or source or '未知'
        if not path:
            continue
        if _ht_is_video(path):
            token = path
        else:
            token = base64.b64encode(json.dumps(
                {'vodPlayFrom': source, 'playUrl': path},
                ensure_ascii=False, separators=(',', ':')).encode('utf-8')).decode('ascii')
        groups.setdefault(quality, []).append('%s$%s' % (title, token))
    picked = []
    for name in sorted(groups):
        if not name.strip().lower().startswith('蓝光4k'):
            continue
        label = '华谊4K' if len(picked) == 0 else '华谊4K·%d' % (len(picked) + 1)
        picked.append((label, groups[name]))
    return picked


def _hy_lookup(name, year):
    cards = []
    for q in _htsz_queries(name):
        try:
            cards = _hy_search(q)
        except Exception as e:
            _hy_say('搜索出错', e)
            return 'retry', None
        if cards:
            break
    if not cards:
        _hy_say('「%s」搜索无结果' % name)
        return 'retry', None
    yq = _gl_year_of(year)
    cands = []
    for i, card in enumerate(cards[:30]):
        cname, cid = text(card.get('name')), text(card.get('id'))
        if not cname or not cid:
            continue
        tier = _htsz_tier(name, cname)
        if tier > 1:
            continue
        yc = _gl_year_of(card.get('year'))
        if yq and yc and yq != yc:
            continue
        if tier == 1 and not (yq and yc):
            continue
        cands.append((tier, i, cid))
    cands.sort()
    if not cands:
        return 'miss', None
    got = None
    for tier, i, mid in cands[:4]:
        try:
            lines = _hy_detail_eps(mid)
        except Exception:
            got = 'retry'
            continue
        if lines:
            _hy_say('「%s」命中 %s' % (name, '/'.join(l[0] for l in lines)))
            return 'ok', lines
        got = 'retry'
    _hy_say('「%s」无蓝光4K线路 %s' % (name, got or ''))
    return got or 'miss', None


def _hy_build(name, year):
    key = norm_key(name) + '|' + _gl_year_of(year)
    state, got = _hy_lookup(name, year)
    ttl = {'ok': HY_TTL_OK, 'miss': HY_TTL_MISS}.get(state, HY_TTL_RETRY)
    with _hy_lock:
        _hy_cache[key] = (got, time.time() + ttl)
        while len(_hy_cache) > _GL_MAX_CACHE:
            _hy_cache.pop(next(iter(_hy_cache)))
    return got


def _hy_attach(vod):
    name = text(vod.get('vod_name'))
    if not name:
        return
    if HY_TOKEN in str(vod.get('vod_play_url') or ''):
        return
    year = vod.get('vod_year')
    key = norm_key(name) + '|' + _gl_year_of(year)
    with _hy_lock:
        item = _hy_cache.get(key)
        if item and item[1] <= time.time():
            _hy_cache.pop(key, None)
            item = None
    got = item[0] if item else _hy_build(name, year)
    if not got:
        return None
    out = []
    for label, eps in got:
        play = '#'.join(
            e if '$' in e and e.split('$', 1)[1].startswith(HY_TOKEN)
            else '%s$%s%s' % (e.split('$', 1)[0], HY_TOKEN, e.split('$', 1)[1])
            if '$' in e else e for e in eps)
        if play:
            out.append((label, play))
    return out or None


def _hy_play(token):

    if token.startswith('http') and _ht_is_video(token):
        return token, {}
    params = json.loads(base64.b64decode(token).decode('utf-8'))
    raw = _hy_post('/api/proto/v5/videoUsableUrl', _ht_secure_body(params))
    f = _ht_pb_parse(_ht_first(_ht_pb_parse(raw), 3, b''))
    headers = {}
    for entry in f.get(6, []):
        ef = _ht_pb_parse(entry)
        k, v = _ht_text(_ht_first(ef, 1)), _ht_text(_ht_first(ef, 2))
        if k:
            headers[k] = v
    return _ht_text(_ht_first(f, 1)), headers


# ---------------------------------------------------------------- 橘汁视频（自建4K）
JZ_TOKEN = '橘汁@'
JZ_HOST = 'https://gdsaj.hzhcbkj.cn'
JZ_UA = 'okhttp/3.12.1'
JZ_PKG = 'com.exxammpea.a1'
JZ_VC = '3026'
JZ_VNAME = '3.0.2.6'
JZ_SAFE = b'OC1A06E197EF10CF3F6058CA7A803B5E'      
JZ_PW_SAFE = b'11GK2we32144LO&hilUITB)FMd1khdaF'
JZ_CERT_MD5 = '6457E81AF1F6D3BC229E33ED60F248A5'
JZ_CERT_SHA1 = '8350E6AAEC7A4D8A174377892B4364CFA2066B85'

def _jz_safecode():
    try:
        raw = (JZ_CERT_MD5 + '######' + JZ_CERT_SHA1 + '~~~~~~' + JZ_PKG + '>>>+++' + JZ_VC).encode()
        e = base64.b64encode(AES.new(JZ_PW_SAFE, AES.MODE_ECB).encrypt(_ht_pad(raw, 16))).decode()
        e2 = base64.b64encode(e.encode()).decode()
        return (e2[:16] + e2[-16:]).upper()
    except Exception:
        return 'SKULPT-JZ-FALLBACK-SAFECODE-000'

JZ_SAFECODE = _jz_safecode()                        
JZ_TTL_OK = 600
JZ_TTL_MISS = 180
JZ_TTL_RETRY = 150
JZ_TIMEOUT = 20
JZ_DEBUG = False

JZ_STRICT_PLAYABLE = True

_jz_lock = _ht_threading.Lock()
_jz_state = {'udid': '', 'token': '', 'rsa2': None, 'ready': False,
             'tried': False, 'last_try': 0.0}
_jz_cache = {}
_jz_pool = ThreadPoolExecutor(1)


def _jz_say(*parts):
    if JZ_DEBUG:
        print('小影4K·橘汁：%s' % ' '.join(str(p) for p in parts))


def _jz_rnd(k):
    chars = '1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
    return ''.join(_ht_random.choice(chars) for _ in range(max(0, k - 1))) + '='


def _jz_http(url, data=None, headers=None, timeout=JZ_TIMEOUT):
    rsp = SESSION.post(url, data=data, headers=headers or {},
                       timeout=timeout, verify=False)
    rsp.raise_for_status()
    return rsp.content


def _jz_login():
    udid = _jz_state['udid']
    body = json.dumps({'username': 'tv_%s' % udid[:10].lower(),
                       'password': _kj_hashlib.md5(('tv' + udid).encode()).hexdigest(),
                       'udid': udid}).encode()
    hh = {'User-Agent': JZ_UA, 'Content-Type': 'application/json'}
    try:
        _jz_http(JZ_HOST + '/api/ex/v3/user/register', body, hh, timeout=10)
    except Exception:
        pass
    d = _jz_http(JZ_HOST + '/api/ex/v3/user/login', body, hh)
    data = json.loads(d).get('data') or {}
    _jz_state['token'] = (data.get('token') or (data.get('user') or {}).get('token') or '')
    _jz_say('登录', '成功' if _jz_state['token'] else '无token')


def _jz_zone():
    ts = int(time.time() * 1000)
    rnd = _jz_rnd(16)
    sign = base64.b64encode(_ht_PKCS1.new(_ht_RSA.import_key(
        base64.b64decode(HT_PUBKEY))).encrypt((str(ts) + rnd).encode())).decode()
    body = (_ht_pb_int(1, ts) + _ht_pb_bytes(2, sign) +
            _ht_pb_bytes(3, rnd) + _ht_pb_bytes(4, rnd) + _ht_pb_bytes(5, rnd))
    P = {'plat': 'tv', 'vOs': '16', '_vOsCode': '36', 'vApp': JZ_VC,
         'vName': JZ_VNAME, 'pkg': JZ_PKG, 'appName': '%E6%A9%98%E6%B1%81',
         'udid': _jz_state['udid'], 'uuid': _jz_state['udid'], 'chid': '10000',
         'androidID': _jz_state['udid'], 'net': '1', 'young': 0, 'tenantId': '*',
         'v': 1, 'device': 0, 'lang': 'zh', 'country': 'CN', 'cpu': 'arm64-v8a'}
    d = _jz_http(JZ_HOST + '/api/v5/find/app/zone', body, {
        'User-Agent': JZ_UA, 'Content-Type': 'application/x-protobuf',
        'Accept': 'application/x-protobuf', 'Cache-Control': 'no-cache',
        'publicParams': json.dumps(P, separators=(',', ':'))})
    top = _ht_pb_parse(d)
    inners = top.get(3) or []
    if not inners:
        raise ValueError('橘汁二级公钥获取失败')
    strs = _ht_pb_parse(inners[0])
    _jz_state['rsa2'] = _ht_PKCS1.new(_ht_RSA.import_key(base64.b64decode(
        (_ht_text(_ht_first(strs, 1)) + _ht_text(_ht_first(strs, 2))
         + _ht_text(_ht_first(strs, 4)) + _ht_text(_ht_first(strs, 5))))))
    _jz_say('二级公钥就绪')


def _jz_hdr():
    ts = int(time.time() * 1000)
    rnd = _jz_rnd(16)
    sig = base64.b64encode(_jz_state['rsa2'].encrypt(
        (str(ts) + rnd + JZ_VC).encode())).decode()
    ao = base64.b64encode(AES.new(JZ_SAFE, AES.MODE_ECB).encrypt(
        _ht_pad((str(ts) + rnd).encode(), 16))).decode()
    udid = _jz_state['udid']
    J = {'country': 'CN', 'vName': JZ_VNAME, 'cpuId': '', 'young': 0,
         'facturer': 'OnePlus', 'pkg': JZ_PKG, 'uuid': udid,
         'resolution': '1080x2256', 'mac': '02%3A00%3A00%3A00%3A00',
         'sig': sig, 'abid': '7470', 'model': 'PJX110', 'plat': 'tv',
         'udid': udid, 'dpi': '480', 'net': '1', 'lang': 'zh',
         'random_str': rnd, 'brand': 'OnePlus', 'timestamp': ts,
         'density': '3.0', 'appName': '%E6%A9%98%E6%B1%81',
         'cpu': 'arm64-v8a', 'chid': '10000', 'carrier': '%E8%81%94%E9%80%9A',
         'sig2': ao[:8], 'v': 1, 'sig3': ao[8:], 'tenantId': '*',
         '_vOsCode': '36', 'vOs': '16', 'vApp': JZ_VC, 'device': 0,
         'androidID': udid}
    h = {'User-Agent': JZ_UA, 'Accept': 'application/json',
         'Cache-Control': 'no-cache',
         'publicParams': json.dumps(J, separators=(',', ':'), ensure_ascii=False)}
    if _jz_state['token']:
        h['token'] = _jz_state['token']
    return h


def _jz_secure_map(param):

    ts = int(time.time() * 1000)
    rnd = _jz_rnd(16)
    b64 = base64.b64encode(AES.new(JZ_SAFECODE.encode(), AES.MODE_ECB).encrypt(
        _ht_pad((param + str(ts)).encode(), 16))).decode()
    return (_ht_pb_bytes(1, rnd + b64[:4]) +
            _ht_pb_bytes(2, b64[4:]) +
            _ht_pb_bytes(3, _jz_rnd(20)) + _ht_pb_int(4, ts) +
            _ht_pb_bytes(5, rnd))


def _jz_ensure():
    try:
        if _jz_state['ready']:
            return True
        now = time.time()
        if _jz_state['tried'] and now - _jz_state['last_try'] < 60:
            return False
        _jz_state['tried'] = True
        _jz_state['last_try'] = now
        if not _jz_state['udid']:
            _jz_state['udid'] = _kj_hashlib.md5(
                str(time.time()).encode()).hexdigest()[:16].upper()
        for _ in range(3):
            try:
                _jz_login()
                _jz_zone()
                if _jz_state['rsa2'] is not None:
                    _jz_state['ready'] = True
                    break
            except Exception as e:
                _jz_say('初始化失败', e)
            time.sleep(1)
    except Exception:
        _jz_state['ready'] = False
    return bool(_jz_state['ready'])


def _jz_warm():
    _jz_ensure()


def _jz_post(path, mapkv):
    if not _jz_ensure():
        raise RuntimeError('橘汁接口未就绪')
    hh = _jz_hdr()
    hh['Content-Type'] = 'application/x-protobuf'
    hh['Accept'] = 'application/x-protobuf'
    d = _jz_http(JZ_HOST + path, _jz_secure_map(mapkv), hh)
    top = _ht_pb_parse(d)
    code = _ht_first(top, 1, 0)
    if code != 200:
        raise RuntimeError('橘汁接口 code=%s' % code)
    datas = top.get(3) or []
    if not datas:
        raise RuntimeError('橘汁接口无数据')
    return datas[0]


def _jz_search(name):
    data = _jz_post('/api/proto/v5/drama/search',
                    'page=1&pagesize=24&searchKeys=%s' % name)
    page = _ht_pb_parse(data)
    out = []
    for item in page.get(1, []):
        if not isinstance(item, bytes):
            continue
        f = _ht_pb_parse(item)
        out.append({'id': str(_ht_first(f, 3, 0)), 'name': _ht_text(_ht_first(f, 5)),
                    'year': str(_ht_first(f, 14, ''))})
    return out


def _jz_detail_eps(mid):

    data = _jz_post('/api/proto/v5/drama/getDetail', 'id=' + str(mid))
    f = _ht_pb_parse(data)
    groups = {}
    for idx, item in enumerate(f.get(29, [])):
        vf = _ht_pb_parse(item)
        title = _ht_text(_ht_first(vf, 2)) or ''
        path = _ht_text(_ht_first(vf, 4))
        src = _ht_text(_ht_first(vf, 9))
        src_cn = _ht_text(_ht_first(vf, 10))
        if not path:
            continue
        if not title:
            title = '第%d集' % (src_cn and 0 or idx + 1)
        if _ht_is_video(path):
            token = path
        else:
            token = base64.b64encode(json.dumps(
                {'vodPlayFrom': src, 'playUrl': path},
                ensure_ascii=False, separators=(',', ':')).encode('utf-8')).decode('ascii')
        line = src_cn or src or '正片'
        groups.setdefault(line, []).append('%s$%s' % (title, token))
    picked = []
    for name in sorted(groups):
        if '自建' not in name:
            continue
        picked.append((name, groups[name]))
    return picked


def _jz_line_playable(eps):

    if not eps:
        return False
    try:
        tok = eps[0].split('$', 1)[1]
        url, _hh = _jz_play(tok)
    except Exception:
        return False
    return bool(url) and url.startswith(('http://', 'https://'))


def _jz_lookup(name, year):
    cards = []
    for q in _htsz_queries(name):
        try:
            cards = _jz_search(q)
        except Exception as e:
            _jz_say('搜索出错', e)
            return 'retry', None
        if cards:
            break
    if not cards:
        _jz_say('「%s」搜索无结果' % name)
        return 'retry', None
    yq = _gl_year_of(year)
    cands = []
    for i, card in enumerate(cards[:30]):
        cname, cid = text(card.get('name')), text(card.get('id'))
        if not cname or not cid:
            continue
        tier = _htsz_tier(name, cname)
        if tier > 1:
            continue
        yc = _gl_year_of(card.get('year'))
        if yq and yc and yq != yc:
            continue
        if tier == 1 and not (yq and yc):
            continue
        cands.append((tier, i, cid))
    cands.sort()
    if not cands:
        return 'miss', None
    top = cands[:4]

    def _cand_work(tier_i_mid):

        try:
            lines = _jz_detail_eps(tier_i_mid[2])
        except Exception:
            return 'retry', None
        if not lines:
            return 'retry', None
        if JZ_STRICT_PLAYABLE:
            lines = [x for x in lines if _jz_line_playable(x[1])]
            if not lines:
                return 'retry', None
        return 'ok', [('橘汁4K' if k == 0 else '橘汁4K·%d' % (k + 1), eps)
                      for k, (_nm, eps) in enumerate(lines)]

    if len(top) > 1:
        try:
            results = list(_probe_pool.map(_cand_work, top))
        except Exception:
            results = [_cand_work(c) for c in top]
    else:
        results = [_cand_work(top[0])]
    got = None
    for st, ln in results:
        if st == 'ok':
            _jz_say('「%s」命中 %d 条自建线路' % (name, len(ln)))
            return 'ok', ln
        got = st or got
    _jz_say('「%s」无自建线路 %s' % (name, got or ''))
    return got or 'miss', None


def _jz_build(name, year):
    key = norm_key(name) + '|' + _gl_year_of(year)
    state, got = _jz_lookup(name, year)
    ttl = {'ok': JZ_TTL_OK, 'miss': JZ_TTL_MISS}.get(state, JZ_TTL_RETRY)
    with _jz_lock:
        _jz_cache[key] = (got, time.time() + ttl)
        while len(_jz_cache) > _GL_MAX_CACHE:
            _jz_cache.pop(next(iter(_jz_cache)))
    return got


def _jz_attach(vod):
    name = text(vod.get('vod_name'))
    if not name:
        return
    if JZ_TOKEN in str(vod.get('vod_play_url') or ''):
        return
    year = vod.get('vod_year')
    key = norm_key(name) + '|' + _gl_year_of(year)
    with _jz_lock:
        item = _jz_cache.get(key)
        if item and item[1] <= time.time():
            _jz_cache.pop(key, None)
            item = None
    got = item[0] if item else _jz_build(name, year)
    if not got:
        return None
    out = []
    for label, eps in got:
        play = '#'.join(
            e if '$' in e and e.split('$', 1)[1].startswith(JZ_TOKEN)
            else '%s$%s%s' % (e.split('$', 1)[0], JZ_TOKEN, e.split('$', 1)[1])
            if '$' in e else e for e in eps)
        if play:
            out.append((label, play))
    return out or None


def _jz_play(token):

    headers = {'User-Agent': JZ_UA}
    if token.startswith('http') and _ht_is_video(token):
        return token, headers
    params = json.loads(base64.b64decode(token).decode('utf-8'))
    qs = 'vodPlayFrom=%s&playUrl=%s' % (
        _kj_uparse.quote(text(params.get('vodPlayFrom'))),
        _kj_uparse.quote(text(params.get('playUrl')), safe=''))
    data = _jz_post('/api/proto/v5/videoUsableUrl', qs)
    f = _ht_pb_parse(data)
    got = _ht_text(_ht_first(f, 1))
    if not got:
        mm = re.search(rb'https?://[\x21-\x7e]+', data)
        if mm:
            got = mm.group(0).decode('utf-8', 'replace')
    return got, headers


# 【追加块 · 小苹果 真蓝光4K 线路】
PG_CONFIG_URLS = ('https://xpgandroid03-1372779881.cos.ap-beijing.myqcloud.com/app_xpg_android.txt',)
PG_HOST_DEFAULT = 'http://122.228.193.199:30399'
PG_HOST_FIXED = ''                        
PG_COMMON_KEY = 'ed5fdsgucxumegqa'        
PG_PUBKEY = ('MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCduNEnfxGaLuQRk5ABzXHhPV43zi00sCHjLo8BYc+Wi6xXm2b4v0i28Sq4WlNCKhseft9fz8kO/qLr6/022o1RcuOU7e4GFL3U9WnNODwRBYSYWd+K8nqpI/tAUDmZEBGRWqjrc7x6aMl3A+xpnWkLbPCLsuhbuuUE3tv09oeOpwIDAQAB')
PG_SAFE_CODE = 'S0VNDTJHOFHHCNMRAW5IV2TOS2PBPQ=='    
PG_DATA_IV = 'OC1A06E197EF10CF3F6058CA7A803B5E'      
PG_PKG = 'com.juechufsh.android.xpg1'
PG_VERSION = '1.0.0.3'
PG_TOKEN = '小苹果@'
PG_LINE_PREFIX = '真蓝光4k'               
PG_TTL_OK = 600
PG_TTL_MISS = 120
PG_TTL_RETRY = 120
PG_TIMEOUT = 12
PG_DEBUG = False

_pg_lock = threading.Lock()
_pg_state = {'host': '', 'ready': False}
_pg_cache = {}
_pg_pool = ThreadPoolExecutor(1)


def _pg_say(*parts):
    if PG_DEBUG:
        print('小苹果4K·真蓝光：%s' % ' '.join(str(p) for p in parts))


def _pg_device_json(uid):

    u = uid.upper()
    return ('{"country":"CN","vName":"' + PG_VERSION + '","cpuId":"MT6893Z%2FCZA","young":0,'
            '"facturer":"Xiaomi","pkg":"' + PG_PKG + '","uuid":"' + u + '","resolution":"1080x2272",'
            '"mac":"02%3A00%3A00%3A00%3A00%3A00","abid":"397","model":"M2012K11AC",'
            '"plat":"android","udid":"' + u + '","dpi":"440","net":"1","lang":"zh",'
            '"brand":"Xiaomi","density":"2.75","appName":"小苹果",'
            '"cpu":"arm64-v8a","chid":"10000","carrier":"%E8%81%94%E9%80%9A",'
            '"_vOsCode":30,"vOs":"11","v":1,"tenantId":"","vApp":"' + PG_VERSION.replace('.', '') + '",'
            '"device":0,"androidID":"' + u[:16] + '"')


def _pg_pub_headers():
    ts = int(time.time() * 1000)
    r16 = _ht_random_str(16)
    sig = _ht_rsa_enc(str(ts) + r16 + PG_VERSION.replace('.', ''), PG_PUBKEY)
    sig23 = _ht_aes_ecb_enc(str(ts) + r16, PG_DATA_IV)
    body = (_pg_device_json(_ht_uuid.uuid4().hex)
            + ',"sig":"%s","random_str":"%s","timestamp":%d,"sig2":"%s","sig3":"%s"}'
            % (sig, r16, ts, sig23[:8], sig23[8:]))
    params = _ht_aes_cbc_hex(body, PG_COMMON_KEY)
    return {
        'User-Agent': 'okhttp/3.12.1', 'Accept': 'application/x-protobuf',
        'Content-Type': 'application/x-protobuf',
        'publicParams': json.dumps({'paramsData': params}, separators=(',', ':')),
    }


def _pg_secure_body(params):
    ts = int(time.time() * 1000)
    random8 = _ht_random_str(8)
    fake20 = _ht_random_str(20)
    query = '&'.join('%s=%s' % (k, v) for k, v in params.items() if v is not None and str(v) != '')
    encrypted = random8 + _ht_aes_ecb_enc(query + str(ts), PG_SAFE_CODE)
    return b''.join([
        _ht_pb_bytes(1, encrypted[:20]), _ht_pb_bytes(2, encrypted[20:]),
        _ht_pb_bytes(3, fake20), _ht_pb_int(4, ts), _ht_pb_bytes(5, random8),
    ])


def _pg_post(path, body):
    if not _pg_ready():
        raise RuntimeError('小苹果接口未就绪')
    rsp = SESSION.post(_pg_state['host'] + path, data=body, headers=_pg_pub_headers(), timeout=PG_TIMEOUT)
    rsp.raise_for_status()
    return rsp.content


def _pg_resolve_host():
    with _pg_lock:
        if _pg_state['ready']:
            return _pg_state['host']
        _pg_state['ready'] = True
    host = PG_HOST_FIXED or ''
    if not host:
        for u in PG_CONFIG_URLS:
            try:
                j = SESSION.get(u, timeout=8).json()
                host = text(j.get('domain')).strip().rstrip('/')
                if host:
                    break
            except Exception as e:
                _pg_say('配置获取失败', u, e)
    if not host:
        host = PG_HOST_DEFAULT
    with _pg_lock:
        _pg_state['host'] = host
    _pg_say('API host:', host)
    return host


def _pg_warm():
    try:
        _pg_resolve_host()
    except Exception as e:
        _pg_say('预热失败', e)


def _pg_ready():

    if not _pg_state['host']:
        with _pg_lock:
            if not _pg_state['host']:
                _pg_state['ready'] = False
        try:
            _pg_resolve_host()
        except Exception as e:
            _pg_say('host 解析失败', e)
        if not _pg_state['host']:
            _pg_state['host'] = PG_HOST_DEFAULT
    return bool(_pg_state['host'])


def _pg_search(name):
    raw = _pg_post('/api/proto/v5/drama/search',
                   _pg_secure_body({'searchKeys': name, 'page': '1', 'pagesize': '21'}))
    page = _ht_pb_parse(_ht_api_data(raw))
    out = []
    for item in page.get(1, []):
        if not isinstance(item, bytes):
            continue
        f = _ht_pb_parse(item)
        out.append({'id': str(_ht_first(f, 3, 0)), 'name': _ht_text(_ht_first(f, 5)),
                    'year': str(_ht_first(f, 14, ''))})
    return out


def _pg_detail_eps(mid):

    raw = _pg_post('/api/proto/v5/drama/getDetail', _pg_secure_body({'id': str(mid)}))
    f = _ht_pb_parse(_ht_api_data(raw))
    groups = {}
    for item in f.get(29, []):
        if not isinstance(item, bytes):
            continue
        vf = _ht_pb_parse(item)
        quality = _ht_text(_ht_first(vf, 10)).strip() or _ht_text(_ht_first(vf, 9)).strip() or '未知'
        path = _ht_text(_ht_first(vf, 4))
        title = _ht_text(_ht_first(vf, 3)) or _ht_text(_ht_first(vf, 2)) or '播放'
        if not path or not quality.lower().startswith(PG_LINE_PREFIX):
            continue
        token = base64.b64encode(json.dumps(
            {'vodPlayFrom': _ht_text(_ht_first(vf, 9)) or '播放', 'playUrl': path},
            ensure_ascii=False, separators=(',', ':')).encode('utf-8')).decode('ascii')
        groups.setdefault(quality, []).append('%s$%s' % (title, token))
    picked = []
    for name in sorted(groups):
        label = '真蓝光4K' if len(picked) == 0 else '真蓝光4K·%d' % (len(picked) + 1)
        picked.append((label, groups[name]))
    return picked


def _pg_lookup(name, year):
    cards = []
    for q in _htsz_queries(name):
        try:
            cards = _pg_search(q)
        except Exception as e:
            _pg_say('搜索出错', e)
            return 'retry', None
        if cards:
            break
    if not cards:
        _pg_say('「%s」搜索无结果' % name)
        return 'retry', None
    yq = _gl_year_of(year)
    cands = []
    for i, card in enumerate(cards[:30]):
        cname = text(card.get('name'))
        cid = text(card.get('id'))
        if not cname or not cid:
            continue
        tier = _htsz_tier(name, cname)
        if tier > 1:
            continue
        yc = _gl_year_of(card.get('year'))
        if yq and yc and yq != yc:
            continue
        if tier == 1 and not (yq and yc):
            continue
        cands.append((tier, i, cid))
    cands.sort()
    _pg_say('「%s」候选 %d' % (name, len(cands)))
    if not cands:
        return 'miss', None
    got = None
    for tier, i, mid in cands[:4]:
        try:
            lines = _pg_detail_eps(mid)
        except Exception:
            got = 'retry'
            continue
        if lines:
            _pg_say('「%s」命中 %s' % (name, '/'.join(l[0] for l in lines)))
            return 'ok', lines
        got = 'retry'
    _pg_say('「%s」无真蓝光4K线路 %s' % (name, got or ''))
    return got or 'miss', None


def _pg_build(name, year):
    key = norm_key(name) + '|' + _gl_year_of(year)
    state, got = _pg_lookup(name, year)
    ttl = {'ok': PG_TTL_OK, 'miss': PG_TTL_MISS}.get(state, PG_TTL_RETRY)
    with _pg_lock:
        _pg_cache[key] = (got, time.time() + ttl)
        while len(_pg_cache) > _GL_MAX_CACHE:
            _pg_cache.pop(next(iter(_pg_cache)))
    return got


def _pg_attach(vod):
    name = text(vod.get('vod_name'))
    if not name:
        return
    if PG_TOKEN in str(vod.get('vod_play_url') or ''):
        return
    year = vod.get('vod_year')
    key = norm_key(name) + '|' + _gl_year_of(year)
    with _pg_lock:
        item = _pg_cache.get(key)
        if item and item[1] <= time.time():
            _pg_cache.pop(key, None)
            item = None
    got = item[0] if item else _pg_build(name, year)
    if not got:
        return None
    out = []
    for label, eps in got:
        play = '#'.join('%s$%s%s' % (e.split('$', 1)[0], PG_TOKEN, e.split('$', 1)[1])
                        if '$' in e else e for e in eps)
        if play:
            out.append((label, play))
    return out or None


def _pg_play(token):

    if token.startswith('http') and _ht_is_video(token):
        return token, {}
    params = json.loads(base64.b64decode(token).decode('utf-8'))
    raw = _pg_post('/api/proto/v5/videoUsableUrl', _pg_secure_body(params))
    f = _ht_pb_parse(_ht_api_data(raw))
    headers = {}
    for entry in f.get(6, []):
        ef = _ht_pb_parse(entry)
        k, v = _ht_text(_ht_first(ef, 1)), _ht_text(_ht_first(ef, 2))
        if k:
            headers[k] = v
    return _ht_text(_ht_first(f, 1)), headers


# 【追加块 · 风驰解析（腾讯/芒果/爱奇艺/优酷/B站）】—— 自动抓取解析 key

FC_INI_URL = 'http://fc4k.fc8001.top/api.php?act=ini&app=10000'
FC_API_DOMAIN = 'fc4k.fc8001.top'       
FC_FALLBACK = ''  
FC_TTL = 6 * 3600                       
FC_TIMEOUT = 10
_fc_lock = threading.Lock()
_fc_state = {'api': '', 'at': 0.0}


def _fc_need(url):
    u = str(url or '').lower()
    return any(h in u for h in ('v.qq.com', 'qq.com/x/cover', 'mgtv.com',
                                'iqiyi.com', 'youku.com', 'bilibili.com', 'b23.tv'))


def _fc_rc4(key, data):

    S = list(range(256)); j = 0
    for i in range(256):
        j = (j + S[i] + key[i % len(key)]) & 255
        S[i], S[j] = S[j], S[i]
    out = bytearray(); i = j = 0
    for c in data:
        i = (i + 1) & 255; j = (j + S[i]) & 255
        S[i], S[j] = S[j], S[i]
        out.append(c ^ S[(S[i] + S[j]) & 255])
    return bytes(out)


def fc_get_api(force=False):

    now = time.time()
    with _fc_lock:
        if not force and _fc_state['api'] and now - _fc_state['at'] < FC_TTL:
            return _fc_state['api']
    try:
        rsp = SESSION.get(FC_INI_URL, headers={'User-Agent': 'okhttp/4.12.0'}, timeout=FC_TIMEOUT)
        body = text(rsp.text)
        if len(body) >= 32 and body[:2] != '{"':
            plain = _fc_rc4(FC_API_DOMAIN.encode('utf-8'), binascii.unhexlify(body))
            cfg = json.loads(plain.decode('utf-8', 'ignore').rstrip('\x00'))
            analysis = (cfg.get('msg') or {}).get('analysis') or []
            if not isinstance(analysis, (list, tuple)):
                analysis = [analysis]
            for item in analysis:
                if not isinstance(item, dict):
                    continue
                u = text(item.get('url'))
                if u and 'php?url=' in u:
                    with _fc_lock:
                        _fc_state['api'] = u
                        _fc_state['at'] = now
                    return u
    except Exception as e:
        try:
            print('风驰解析：自动抓取失败 %s' % str(e)[:60])
        except Exception:
            pass
    return FC_FALLBACK


def fc_parse(url):

    api = fc_get_api()
    if not api:
        return ''
    target = api + urllib.parse.quote(text(url), safe="!'()*")
    try:
        rsp = SESSION.get(target, headers={'User-Agent': 'Mozilla/5.0'}, timeout=8)
        got = text(object_of(rsp.text).get('url') or '')
        if got and 'error.mp4' not in got:
            if got.startswith('//'):
                got = 'https:' + got
            if got.startswith(('http://', 'https://')):
                return got
    except Exception:
        pass
    return ''



# 【 电影猎手三条 4K 线路】
import hashlib as _dyls_hashlib
import hmac as _dyls_hmac
import random as _dyls_random
import urllib.parse as _dyls_up

DYLS_RC4_KEY = bytearray(b'IPQMhHPWlq8vBlR3bbqDL9lfiCkRQ5Dn')
DYLS_HMAC_KEY = b'635a580fcb5dc6e60caa39c31a7bde48'
DYLS_RSA_N_HEX = (
    'd3617f90f839036357e2a6792529ecf9b8e154c082e896d38932a96e0360'
    '89753e2a4a2b83a0e3efa812ebc801f259616d42825e321dca09c73ebc551'
    'd67f39b38acabd3fd6b09970640a4ef84a4825c762ca1dafe6373f62be0e9'
    '8cd0e69405504592d037e898605756daaf065397302471a7af6859a32c9df'
    '8e7055fb427bbc76d7cd4224a812dd5d235f33d020e6a7510eb242dc2a81e'
    'b9109dc04565736534dc5d274c5bd8b7ab31193dac0f34f7b9c8f61b31922'
    '85cb72baaf1199d12b5a1a93aeff8a17fb8b03c9a9d73eebc65812699dab0'
    'ba73af45d8eaf3d7d03157a59aa7110fd4587b4f2ffb10f11bd0a8f73ee17'
    '17193b14aae331921dbdb8d6b')
DYLS_RSA_E = 65537
DYLS_CONFIG_URLS = [
    'https://w3gdvrh.dyls.vip/public/drafts/config_v7.txt',
    'https://sougu2vv1.s3.ap-northeast-1.amazonaws.com/public/drafts/config_v7.txt',
]
DYLS_API_FALLBACK = 'https://rnn57nfgn.qlpru.cn/api'
DYLS_HEADERS = {
    'User-Agent': 'Android',
    'Accept': 'application/prs.55App.v2+json',
    'X-Client-Setting': '{"pure-mode":0}',
    'X-Client-UUID': '{"device_id":"b1e50847d25f4c4bbba036f0093487f6","type":1,"brand":"Xiaomi","model":"M2102J2SC","system_version":33,"sdk_version":"3.1.2.1"}',
    'X-Client-Version': '3095',
    'X-App-Version': '3095',
    'X-App-Lang': 'zh_CN',
    'Connection': 'keep-alive',
}
DYLS_LINES = ('尊享4k', '4k-官方线路c', '4k-mj')   
DYLS_TOKEN = 'dyls@'
DYLS_PLAY_UA = 'Lavf/58.29.100'
DYLS_DEBUG = False
DYLS_TTL_OK = 600
DYLS_TTL_MISS = 120
DYLS_TTL_RETRY = 120
DYLS_TIMEOUT = 8

_dyls_lock = threading.Lock()
_dyls_state = {'host': '', 'ready': False}
_dyls_cache = {}                  
_dyls_pool = ThreadPoolExecutor(1)


def _dyls_say(*parts):
    if DYLS_DEBUG:
        print('爱优腾芒哔·电影猎手：%s' % ' '.join(str(p) for p in parts))


def _dyls_rc4(key, data):
    key = bytearray(key)
    data = bytearray(data)
    s = list(range(256))
    j = 0
    for i in range(256):
        j = (j + s[i] + key[i % len(key)]) & 0xff
        s[i], s[j] = s[j], s[i]
    out = bytearray()
    i = j = 0
    for c in data:
        i = (i + 1) & 0xff
        j = (j + s[i]) & 0xff
        s[i], s[j] = s[j], s[i]
        out.append(c ^ s[(s[i] + s[j]) & 0xff])
    return bytes(out)


def _dyls_cfg_decrypt(cipher_b64):
    std = cipher_b64.replace('-', '+').replace('_', '/')
    std += '=' * ((4 - len(std) % 4) % 4)
    return _dyls_rc4(DYLS_RC4_KEY, base64.b64decode(std)).decode('utf-8', 'replace')


def _dyls_b2i(bs):
    n = 0
    for c in bytearray(bs):
        n = n << 8 | c
    return n


def _dyls_i2b(n, length):
    b = bytearray(length)
    for i in range(length - 1, -1, -1):
        b[i] = n & 255
        n >>= 8
    return bytes(b)


def _dyls_rsa_encrypt(data):

    n = int(DYLS_RSA_N_HEX, 16)
    k = (n.bit_length() + 7) // 8
    chunk = k - 11
    data = bytearray(data)
    out = bytearray()
    for i in range(0, len(data), chunk):
        block = data[i:i + chunk]
        m = bytearray([0, 2])
        for _ in range(k - len(block) - 3):
            m.append(_dyls_random.randint(1, 255))
        m.append(0)
        m += block
        out += bytearray(_dyls_i2b(pow(_dyls_b2i(m), DYLS_RSA_E, n), k))
    return base64.urlsafe_b64encode(bytes(out)).decode('ascii').replace('=', '')


def _dyls_sign(params):

    p = {}
    for k, v in (params or {}).items():
        if v is not None and k not in ('timestamp', 'sign'):
            p[k] = v
    p['timestamp'] = str(int(time.time()))
    js = json.dumps(p, separators=(', ', ': '))
    pack = _dyls_rsa_encrypt(js.encode('utf-8'))
    sig = _dyls_hmac.new(DYLS_HMAC_KEY, pack.encode('ascii'), _dyls_hashlib.md5).hexdigest()
    return {'pack': pack, 'signature': sig}


def _dyls_host():
    with _dyls_lock:
        if _dyls_state['ready']:
            return _dyls_state['host']
        _dyls_state['ready'] = True
    host = ''
    for u in DYLS_CONFIG_URLS:
        try:
            rsp = SESSION.get(u, headers=DYLS_HEADERS, timeout=8)
            txt = text(rsp.text).strip()
            if not txt:
                continue
            if re.match(r'^[0-9a-fA-F]+$', txt) and len(txt) % 2 == 0:
                txt = bytearray.fromhex(txt).decode('ascii')
            cfg = object_of(_dyls_cfg_decrypt(txt))
            host = (cfg.get('api_service') or '').strip().rstrip('/')
            if host:
                break
        except Exception as e:
            _dyls_say('引导配置失败', u, e)
            continue
    if not host:
        host = DYLS_API_FALLBACK
    with _dyls_lock:
        _dyls_state['host'] = host
    _dyls_say('API host:', host)
    return host


def _dyls_warm():
    try:
        _dyls_host()
    except Exception as e:
        _dyls_say('预热失败', e)


def _dyls_api(path, params=None):
    host = _dyls_host()
    qs = _dyls_sign(params or {})
    h = dict(DYLS_HEADERS)
    h['timestamp'] = str(int(time.time()))
    url = host + path + '?' + _dyls_up.urlencode(qs)
    rsp = SESSION.get(url, headers=h, timeout=DYLS_TIMEOUT)
    if rsp.status_code != 200:
        raise Exception('HTTP %s' % rsp.status_code)
    data = object_of(rsp.text)
    if not isinstance(data, dict):
        raise Exception('响应非 JSON')
    return data


def _dyls_lookup(name, year):

    try:
        j = _dyls_api('/v1/movie/search', {'keyword': name, 'page': 1, 'pageSize': 20})
        cards = ((j.get('data') or {}).get('list')) or []
    except Exception as e:
        _dyls_say('搜索出错', e)
        return 'retry', None
    if not cards:
        _dyls_say('「%s」搜索无结果' % name)
        return 'retry', None
    yq = _gl_year_of(year)
    cands = []
    for i, card in enumerate(cards[:30]):
        cname = text(card.get('vod_name') or card.get('name'))
        cid = text(card.get('vod_id') or card.get('id'))
        if not cname or not cid:
            continue
        tier = _gl_tier(name, cname)
        if tier > 1:
            continue
        yc = _gl_year_of(card.get('year') or card.get('dynamic') or card.get('label') or card.get('vod_remarks'))
        if yq and yc and yq != yc:
            continue
        if tier == 1 and not (yq and yc):
            continue
        cands.append((tier, i, cid))
    cands.sort()
    _dyls_say('「%s」候选 %d' % (name, len(cands)))
    if not cands:
        return 'miss', None
    got = None
    for tier, i, mid in cands[:4]:
        try:
            d = (_dyls_api('/v1/movie/detail', {'id': mid}).get('data')) or {}
        except Exception:
            got = 'retry'
            continue
        labels, blocks = [], []
        for pf in (d.get('play_from') or []):
            code = text(pf.get('code'))
            nm = (text(pf.get('name')) or code).strip()
            if nm.lower() not in DYLS_LINES:
                continue
            eps = pf.get('list') or []
            if not eps:
                try:
                    eps = (_dyls_api('/v1/movie_addr/list',
                                     {'movie_id': mid, 'from_code': code}).get('data')) or []
                except Exception:
                    eps = []
            if not eps:
                continue
            urls = []
            for ep in eps:
                eid = text(ep.get('episode_id'))
                purl = text(ep.get('play_url') or '')
                urls.append('%s$%s@@%s@@%s@@%s' % (text(ep.get('episode_name')) or '正片',
                                                   mid, code, eid, purl))
            if urls:
                labels.append(nm)
                blocks.append('#'.join(urls))
        if labels:
            _dyls_say('「%s」命中 %s' % (name, '/'.join(labels)))
            return 'ok', (labels, blocks)
        if not d:
            got = 'retry'
    _dyls_say('「%s」无白名单线路 %s' % (name, got or ''))
    return got or 'miss', None


def _dyls_build(name, year):
    key = norm_key(name) + '|' + _gl_year_of(year)
    state, got = _dyls_lookup(name, year)
    ttl = {'ok': DYLS_TTL_OK, 'miss': DYLS_TTL_MISS}.get(state, DYLS_TTL_RETRY)
    with _dyls_lock:
        _dyls_cache[key] = (got, time.time() + ttl)
        while len(_dyls_cache) > _GL_MAX_CACHE:
            _dyls_cache.pop(next(iter(_dyls_cache)))
    return got


def _dyls_enc(value):
    return base64.urlsafe_b64encode(str(value).encode('utf-8')).decode('ascii')


def _dyls_dec(value):
    pad = '=' * (-len(value) % 4)
    return base64.urlsafe_b64decode(value + pad).decode('utf-8', 'replace')


def _dyls_tokenized(block, old_url, vid):

    table = []
    for line in old_url.split('$$$'):
        table.append([e.split('$', 1)[1] if '$' in e else '' for e in line.split('#')])
    first = table[0] if table else []
    out = []
    for i, entry in enumerate(block.split('#')):
        sep = entry.find('$')
        if not entry or sep <= 0 or sep >= len(entry) - 1:
            continue
        seg = entry[sep + 1:].split('@@')
        if len(seg) != 4:
            out.append(entry)          
            continue
        fb = first[i] if i < len(first) and first[i] else (first[0] if first and first[0] else '')
        out.append('%s$%s%s@%s@%s@%s@%s@%s@%d' % (
            entry[:sep], DYLS_TOKEN,
            _dyls_enc(seg[0]), _dyls_enc(seg[1]), _dyls_enc(seg[2]), _dyls_enc(seg[3]),
            _dyls_enc(fb), _dyls_enc(vid or ''), i))
    return '#'.join(out)


def _dyls_attach(vod):

    name = text(vod.get('vod_name'))
    if not name:
        return None
    old_url = str(vod.get('vod_play_url') or '')
    if DYLS_TOKEN in old_url:
        return None
    year = vod.get('vod_year')
    key = norm_key(name) + '|' + _gl_year_of(year)
    with _dyls_lock:
        item = _dyls_cache.get(key)
        if item and item[1] <= time.time():
            _dyls_cache.pop(key, None)
            item = None
    got = item[0] if item else _dyls_build(name, year)
    if not got:
        return None
    labels, blocks = got
    out = []
    for lab, block in zip(labels, blocks):
        play = _dyls_tokenized(block, old_url, vod.get('vod_id'))
        if play:
            out.append((lab, play))
    _dyls_say('已挂载', name, '/'.join(labels))
    return out or None


def _dyls_play(tail):

    mid = code = eid = purl = fb = vid = ''
    idx = 0
    try:
        parts = tail[len(DYLS_TOKEN):].split('@')
        mid, code, eid, purl = (_dyls_dec(parts[0]), _dyls_dec(parts[1]),
                                _dyls_dec(parts[2]), _dyls_dec(parts[3]))
        fb = _dyls_dec(parts[4]) if len(parts) > 4 and parts[4] else ''
        vid = _dyls_dec(parts[5]) if len(parts) > 5 and parts[5] else ''
        idx = int(parts[6]) if len(parts) > 6 and parts[6].isdigit() else 0
    except Exception as e:
        _dyls_say('标识解不开', e)
    url = ''
    if purl.startswith('http'):
        url = purl                 
    elif mid and code and eid and purl:
        try:
            j = _dyls_api('/v1/movie_addr/parse_url', {
                'movie_id': mid, 'episode_id': eid, 'from_code': code,
                'play_url': purl, 'type': 'play'})
            url = text((j.get('data') or {}).get('play_url'))
        except Exception as e:
            _dyls_say('取流出错', e)
    if url:
        return {'parse': 0, 'url': url, 'header': {'User-Agent': DYLS_PLAY_UA}}

    if fb and fb.startswith(('http://', 'https://')):
        if _fc_need(fb):
            got = fc_parse(fb)
            if got:
                return {'parse': 0, 'url': got, 'header': {'User-Agent': 'Mozilla/5.0'}}
        return {'parse': 1, 'url': fb, 'header': {'User-Agent': ANDROID_UA}}
    return {'parse': 0, 'url': '', 'header': {'User-Agent': ANDROID_UA}}


# 【外挂线路并行挂载】
_ATTACH_PROVIDERS = (_ht_attach, _sz_attach, _dd_attach, _kav_attach,
                     _kj_attach, _hy_attach, _jz_attach, _pg_attach, _dyls_attach)

_attach_pool = ThreadPoolExecutor(8)


def _attach_run(fn, vod):

    try:
        return fn(vod) or []
    except Exception:
        return []


ATTACH_WAIT = 8   

def _attach_all(vod, pool=None):

    pool = pool or _attach_pool
    try:
        futs = [pool.submit(_attach_run, fn, vod) for fn in _ATTACH_PROVIDERS]
        results = []
        deadline = time.time() + ATTACH_WAIT
        for fut in futs:
            remain = deadline - time.time()
            if remain <= 0:
                results.append([])
                continue
            try:
                results.append(fut.result(timeout=remain))
            except Exception:
                results.append([])
    except Exception:
        results = [_attach_run(fn, vod) for fn in _ATTACH_PROVIDERS]
    pairs = []
    old_from_s = str(vod.get('vod_play_from') or '')
    old_url_s = str(vod.get('vod_play_url') or '')
    if old_from_s and old_url_s:
        pairs = list(zip(old_from_s.split('$$$'), old_url_s.split('$$$')))
    seen = {}
    for pair_from in pairs:
        seen[pair_from[0]] = seen.get(pair_from[0], 0) + 1
    for got in results:
        for label, play in got:
            if label in seen:
                seen[label] += 1
                label = '%s·%d' % (label, seen[label])   
            else:
                seen[label] = 1
            pairs.append((label, play))
    if pairs:
        vod['vod_play_from'] = '$$$'.join(p[0] for p in pairs)
        vod['vod_play_url'] = '$$$'.join(p[1] for p in pairs)
    try:
        _reorder_lines(vod)   
    except Exception:
        pass

    try:
        _speed_apply_async(vod)
    except Exception:
        pass

    try:
        _sz_prewarm_async(vod)
    except Exception:
        pass


# ---- 详情页结果缓存 ----
_DETAIL_TTL = 600
_play_cache = {}            
_PLAY_TTL = 1800            
_detail_cache = {}          
_detail_lock = threading.RLock()
_speed_bg_pool = ThreadPoolExecutor(8)


_WARM_N = 20         
_warm_pool = ThreadPoolExecutor(4)
_warm_attach_pool = ThreadPoolExecutor(7)   
_warming = set()     


def _detail_get(vid):

    with _detail_lock:
        ent = _detail_cache.get(vid)
        if ent and ent[1] > time.time():
            return copy.deepcopy(ent[0])
        if ent:
            _detail_cache.pop(vid, None)
    return None


def _detail_put(vid, res):
    with _detail_lock:
        _detail_cache[vid] = (copy.deepcopy(res), time.time() + _DETAIL_TTL)
        while len(_detail_cache) > 200:
            _detail_cache.pop(next(iter(_detail_cache)))


def _warm_details(spider, vids):
    try:
        n = 0
        for v in vids or []:
            vid = str(v.get('vod_id') or '') if isinstance(v, dict) else str(v)
            if not vid or n >= _WARM_N:
                continue
            if '__' not in vid:      
                continue
            with _detail_lock:
                if vid in _warming or _detail_get(vid):
                    continue
                _warming.add(vid)
            n += 1
            def job(x=vid):
                try:
                    res = spider._detail(x, pool=_warm_attach_pool)   
                    if res and res.get('vod_name'):
                        _detail_put(x, res)
                except Exception:
                    pass
                finally:
                    with _detail_lock:
                        _warming.discard(x)
            _warm_pool.submit(job)
    except Exception:
        pass


_MUOU_BLOB = (
    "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"
    "d1DW77779LMPdkZ27nhfvxOWEna8vwMSQlWCenslEB693JSXPGSNK2q+a4+yKnlr+FpIhhrgl902Jbub6aapZkuobmYMo6rM"
    "H5LoDQk/eIq3+cBIINCMF4a3V0GCF3FCxIDGn2ojNMyvqSLB2iqKG/3FRTrtAhm0q1frIO22bSti3I+AbqiqhpIWMlqzGRqj"
    "7NMG1kY9Jnr02O9tNUgPrwWEHQVh74XOdeAwCG9zt1WExRKw1OCmItje67X2nGPcXYFm6yObzcnCiDW9Hv59qUEOXqGtXx8L"
    "uQRbOwRxJJm1tQOrtV4GmY5J3XYRfrBOo3m/QTGzmwBrl5jsMKU1IuOr//9viMws7fw7EZkZV/MIyERAVkmuQQKqSb1yzJFk"
    "ebugjlpExtcNGGvzgkFn/16qCy+k7GFCORPPDMl0wciN46WFMSwhnJoR1hcHurGuONYskNrEehF6hczUuE61v966xE2apmrc"
    "phKeGndopOVhvD6jTh3GtRiOkOsuDabzorJPy8scsxqb+BYQWl4G4q333vNz28vWrU1NukkRQxFIO2g4fTuS2QE5p90OAF2F"
    "lwLgH9jzpjPfRLukDzuCQQnPeZppgDm/SjskzSI0qa79KAUDkjo2sxkNXM5GQm4YpOGMykpEjvXp/HRAHmEdSZc96hQI2LQE"
    "Qx0tSFibpc8/2bFvC4V6wJsxTl6RPt75NQYgJ8z+tE/r8Y/lEan0eGp95Tm79kUj0VyUDnRBBRoL5LdeeixMNE9HmpGJMlu7"
    "fvFlmqgSNjTICQCcR3pbk0UYcPzdzKdXTxo2YLBBamKH4eErtMaH5EUNxRdtenh0AkCgooQXy/uwazy+QjZLN6cJ/Rfrixnr"
    "UXsrA4vCDwLp+schDJOVSN2ONCclDH7f3kpXTABeYnPw3Qf/8/4HcQx2QHkPEi++25qnc0uteQJ5VK8MuEgfzn5eGQdOA8/c"
    "9jijzNZpI8Lp6QJG7tFnFyUF27u4lg/7N5vvaeGaRyCjILrKpPEnyDSP+DndxeIymLrZmMmEB+TrakmbxPtsXusYTqh0QC+b"
    "isYw+LXGuU1WaoN3m43VME1EczVG+BHM7/pBbXVmtrywwMKe4N0m2pWAdIm7T4TgP6j4o9msb5PvoCJVxk6qc2f5RWS6vMTn"
    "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"
)


# 【木偶分类】
_MUOU_NS = None
_MUOU_SP = None
_muou_lock = threading.Lock()


def _muou_ns_load():
    global _MUOU_NS
    if _MUOU_NS is None:
        import base64 as _muou_b64
        import zlib as _muou_zlb
        import types as _muou_types
        _src = _muou_zlb.decompress(_muou_b64.b64decode(_MUOU_BLOB)).decode("utf-8")
        _ns = _muou_types.ModuleType("muou_pan")
        _ns.__dict__["__name__"] = "muou_pan"
        _ns.__dict__["__file__"] = "muou_pan.py"
        exec(compile(_src, "muou_pan.py", "exec"), _ns.__dict__)
        _MUOU_NS = _ns
    return _MUOU_NS


def _muou():

    global _MUOU_SP
    with _muou_lock:
        if _MUOU_SP is None:
            sp = _muou_ns_load().Spider()
            sp.init("{}")
            _MUOU_SP = sp
    return _MUOU_SP


def _muou_filters():

    f = _muou_ns_load().FILTERS_WEBSHARE
    rows = [{"key": "cateId", "name": "分类", "value": f["cateId"]},
            {"key": "by", "name": "排序", "value": f["by"]},
            {"key": "class", "name": "类型", "value": f["class"]},
            {"key": "area", "name": "地区", "value": f["area"]},
            {"key": "year", "name": "年份", "value": f["year"]},
            {"key": "uc", "name": "资源", "value": [{"n": "全部", "v": "0"}, {"n": "仅UC免登", "v": "1"}]},
            {"key": "quark", "name": "夸克", "value": [{"n": "不限", "v": "0"}, {"n": "仅夸克免登", "v": "1"}]}]
    return rows



class Spider(_BaseSpider):

    def __init__(self):
        self.http = Http()
        self._home_cache = (0, None)

    def init(self, extend=""):
        try:
            _dyls_pool.submit(_dyls_warm)
        except Exception:
            pass
        return None

    def getName(self):
        return "爱优腾芒哔"

    # ---------- 首页 ----------
    def homeContent(self, filter=False):
        out = {"class": [{"type_id": t, "type_name": n} for t, n in CATEGORIES]}
        if filter:
            out["filters"] = dict(FILTERS)
            try:
                out["filters"]["muou"] = _muou_filters()
            except Exception as e:
                _log("muou filters", e)
        try:
            ts, cached = self._home_cache
            if cached is None or time.time() - ts >= 600:
                cached = self._cate("recommend", {}, 1)
                self._home_cache = (time.time(), cached)
            out["list"] = [_card(x) for x in cached]

            _warm_details(self, out["list"])
        except Exception as e:
            _log("home", e)
            out["list"] = []
        return out

    def homeVideoContent(self):
        return {"list": self.homeContent(False).get("list", [])}

    # ---------- 分类 ----------
    def categoryContent(self, tid, pg=1, filter=False, extend=None):
        tid = str(tid or "movie").strip()

        if tid in ("muou", "木偶"):
            try:
                try:
                    pg = max(1, int(pg))
                except Exception:
                    pg = 1
                fl = extend if isinstance(extend, dict) else {}
                return _muou().categoryContent("木偶", pg, filter, fl or {})
            except Exception as e:
                _log("muou cate", e)
                return {"list": [], "page": pg, "pagecount": 1, "limit": 90, "total": 0}
        if tid not in CATE_MAP:
            tid = "movie"
        try:
            pg = max(1, int(pg))
        except Exception:
            pg = 1
        fl = extend or {}
        if isinstance(fl, str):
            fl = {}
        try:
            items = self._cate(tid, fl, pg)
            cards = [_card(x) for x in items]

            _warm_details(self, cards)
            return {"list": cards, "page": pg,
                    "pagecount": pg + 1, "limit": 20, "total": pg * 20}
        except Exception as e:
            _log("cate", e)
            return {"list": [], "page": pg, "pagecount": pg, "limit": 20, "total": 0}

    def _cate(self, tid, fl, pg):
        platforms = CATE_MAP.get(tid, CATE_MAP["movie"])
        qq_fp = "sort=75"
        for k in ("itype", "iarea", "iyear"):
            v = fl.get(k)
            if v and str(v) != "-1":
                qq_fp += "&%s=%s" % (k, v)
        # 优酷走专用会话，单独处理
        normal = [pf for pf in platforms if pf[0] != "youku"]
        yk = [pf for pf in platforms if pf[0] == "youku"]
        tasks = [self._cate_task(pf, qq_fp, fl, pg) for pf in normal]
        htmls = self._batch([t[1] for t in tasks])
        all_items = []
        for (pf, _req), html in zip(tasks, htmls):
            if not html:
                continue
            try:
                all_items += self._parse_cate(pf, html, pg)
            except Exception as e:
                _log("cate parse", pf, e)
        for pf in yk:
            try:
                all_items += self._cate_task_yk(pf[1], fl, pg)
            except Exception as e:
                _log("cate youku", e)
        return _merge_results(all_items)

    def _batch(self, reqs):

        results = [""] * len(reqs)
        if not reqs:
            return results
        try:
            from concurrent.futures import ThreadPoolExecutor, as_completed
            with ThreadPoolExecutor(max_workers=min(8, len(reqs))) as ex:
                fut = {}
                for i, r in enumerate(reqs):
                    url, headers, data, jb, method = r
                    fut[ex.submit(self.http.get, url, headers, data, jb, None, method)] = i
                for f in as_completed(fut):
                    try:
                        results[fut[f]] = f.result()
                    except Exception:
                        results[fut[f]] = ""
            return results
        except Exception:
            pass
        # 串行兜底
        for i, r in enumerate(reqs):
            url, headers, data, jb, method = r
            try:
                results[i] = self.http.get(url, headers, data, jb, None, method)
            except Exception:
                results[i] = ""
        return results

    def _cate_task(self, pf, qq_fp, fl, pg):
        platform, chan = pf[0], pf[1]
        if platform == "qq":
            cid = QQ_CHAN.get(chan, 100173)
            h = {"User-Agent": PC_UA, "Content-Type": "application/json",
                 "origin": "https://v.qq.com", "referer": "https://v.qq.com/"}
            if chan in ("sports", "midvideo", "pettv"):
                gp = {"page_params": {"page_type": "channel", "page_id": str(cid), "scene": "channel", "new_mark_label_enabled": "1"},
                      "page_bypass_params": {"params": {"platform_id": "2", "caller_id": "3000010", "data_mode": "default", "user_mode": "default", "page_type": "channel", "page_id": str(cid), "scene": "channel", "new_mark_label_enabled": "1"}, "scene": "channel"},
                      "page_context": None}
                return (platform, ("https://pbaccess.video.qq.com/trpc.vector_layout.page_view.PageService/getPage?video_appid=3000010&vversion_platform=2", h, gp, True, "POST"))
            body = {"page_params": {"channel_id": str(cid), "filter_params": qq_fp, "page_type": "operation", "page_id": "channel_list"}}
            if pg > 1:
                m = pg - 1
                body["page_context"] = {"_ctrl_page_index": str(m), "_ctrl_showed_module_num": str(m),
                    "_ds_cli_6970df954e7a9803_poster_offset": str(m * 12), "_ds_cli_6970df954e7a9803_poster_size": "12",
                    "_merger_mod_cnt": str(m), "page_index": str(m),
                    "sdk_page_ctx": '{"page_offset":%d,"page_size":5,"used_module_num":%d}' % (m, m),
                    "video_un_page_index": str(m)}
            return (platform, ("https://pbaccess.video.qq.com/trpc.multi_vector_layout.mvl_controller.MVLPageHTTPService/getMVLPage?&vversion_platform=2", h, body, True, "POST"))
        if platform == "mgtv":
            url = "https://pianku.api.mgtv.com/rider/list/pcweb/v3?platform=pcweb&channelId=%s&pn=%d&pc=20&hudong=1&_support=10000000&kind=a1&area=a1" % (chan, pg)
            v = fl.get("iyear")
            if v and str(v) != "-1":
                url += "&year=" + str(v)
            return (platform, (url, {"User-Agent": PC_UA, "Referer": "https://www.mgtv.com"}, None, False, "GET"))
        if platform == "iqiyi":
            url = "https://pcw-api.iqiyi.com/search/recommend/list?channel_id=%s&data_type=1&page_id=%d&ret_num=20" % (chan, pg)
            return (platform, (url, {"User-Agent": PC_UA}, None, False, "GET"))
        # bili
        if str(chan).startswith("rank"):
            url = "https://api.bilibili.com/pgc/web/rank/list?day=3&season_type=" + str(chan)[4:]
        else:
            url = "https://api.bilibili.com/pgc/season/index/result?order=2&pagesize=20&type=1&season_type=%s&page=%d&season_status=-1" % (chan, pg)
        return (platform, (url, {"User-Agent": PC_UA, "Referer": "https://www.bilibili.com"}, None, False, "GET"))

    def _cate_task_yk(self, chan, fl, pg):

        if not hasattr(self, "_yk_typeid"):
            self._yk_typeid = {}
        params = {"type": chan}

        for k in ("iarea", "iyear", "itype", "genre", "version"):
            v = fl.get(k)
            if v and str(v) not in ("-1", "", "NON"):
                params[k] = v
        try:
            sid = self._yk_typeid.get(chan, "")
            if not sid or str(pg) == "1":
                sid = self._yk_cf(params)
                self._yk_typeid[chan] = sid
            url = "%s/category/data?session=%s&params=%s&pageNo=%s" % (
                YK_HOST, sid, urllib.parse.quote(json.dumps(params, ensure_ascii=False)), pg)
            data = self.http.get(url, YK_HEADERS, timeout=TIMEOUT)
            fd = (json.loads(data).get("data") or {}).get("filterData") or {}
            out = []
            for it in (fd.get("listData") or []):
                link = it.get("videoLink") or ""
                if "s=" in link:
                    out.append({"title": it.get("title") or "",
                                "pic_url": _abs(it.get("img") or ""),
                                "url": "youku__" + link.split("s=")[-1].split("&")[0],
                                "desc": "优酷视频", "_sort": 0})
            if fd.get("session"):
                self._yk_typeid[chan] = urllib.parse.quote(json.dumps(fd["session"], ensure_ascii=False))
            if out:
                return out
        except Exception as e:
            _log("yk cate", e)

        return self._yk_search_fallback(chan, pg)

    def _yk_search_fallback(self, chan, pg):

        kw = YK_FALLBACK_KW.get(chan, "")
        if not kw:

            kw = str(chan)
        if not kw:
            return []
        out = []
        for page in ({1, max(1, int(pg))} if str(pg) != "1" else {1}):
            try:
                url = YK_SEARCH + "/api/search?pg=%d&keyword=%s" % (page, urllib.parse.quote(kw))
                data = self.http.get(url, YK_HEADERS, timeout=TIMEOUT)
                j = json.loads(data)
                for i in (j.get("pageComponentList") or []):
                    cd = i.get("commonData") or {}
                    sid = cd.get("showId") or cd.get("realShowId")
                    if not sid:
                        continue
                    title = _clean((cd.get("titleDTO") or {}).get("displayName") or "")
                    if not title or not self._is_main(title):
                        continue
                    pic = (cd.get("posterDTO") or {}).get("vThumbUrl") or ""
                    out.append({"title": title, "pic_url": _abs(pic),
                                "url": "youku__" + str(sid), "desc": "优酷视频"})
            except Exception as e:
                _log("yk fallback", e)
        # 去重
        seen, uniq = set(), []
        for it in out:
            if it["url"] in seen:
                continue
            seen.add(it["url"])
            uniq.append(it)
        return uniq[:40]

    def _yk_cf(self, params):
        url = "%s/category/data?params=%s&optionRefresh=1&pageNo=1" % (
            YK_HOST, urllib.parse.quote(json.dumps(params, ensure_ascii=False)))
        data = self.http.get(url, YK_HEADERS, timeout=TIMEOUT)
        fd = (json.loads(data).get("data") or {}).get("filterData") or {}
        return urllib.parse.quote(json.dumps(fd.get("session"), ensure_ascii=False))

    def _parse_cate(self, pf, html, pg):
        j = json.loads(html)
        out = []
        if pf == "qq":
            seen = set()
            def walk(n):
                if isinstance(n, list):
                    for x in n:
                        walk(x)
                elif isinstance(n, dict):
                    p = n.get("params")
                    if isinstance(p, dict) and p.get("cid") and p["cid"] not in seen:
                        title = p.get("title") or p.get("mz_title") or ""
                        if title:
                            seen.add(p["cid"])
                            pic = p.get("image_url_vertical") or p.get("new_pic_vt") or p.get("new_pic_hz") or p.get("pic_276x386") or p.get("image_url") or p.get("ready_image_url") or ""
                            out.append({"title": title, "pic_url": _abs(pic), "url": "qq__" + str(p["cid"]),
                                        "desc": "腾讯视频", "_sort": _parse_sort_time(p.get("publish_date"), p.get("year"))})
                    for k, v in n.items():
                        if k != "params":
                            walk(v)
            walk(j.get("data", j))
        elif pf == "mgtv":
            for it in ((j.get("data") or {}).get("hitDocs") or []):
                mid = it.get("playPartId") or it.get("clipId")
                if it.get("title") and mid:
                    out.append({"title": it["title"], "pic_url": _abs(it.get("img") or ""),
                                "url": "mgtv__" + str(mid), "desc": "芒果视频",
                                "_sort": _parse_sort_time(it.get("se_updateTime"), it.get("year"))})
        elif pf == "iqiyi":
            for it in ((j.get("data") or {}).get("list") or []):
                if it.get("name") and it.get("albumId"):
                    out.append({"title": it["name"], "pic_url": _abs(it.get("imageUrl") or ""),
                                "url": "iqiyi__" + str(it["albumId"]), "desc": "爱奇艺",
                                "_sort": _parse_sort_time(it.get("period"))})
        else:  # bili
            items = ((j.get("data") or {}).get("list")) or []
            if pg > 1 and (j.get("result") or {}).get("list"):
                rl = j["result"]["list"]
                items = rl[(pg - 1) * 20: pg * 20]
            for v in items:
                if v.get("season_id") and v.get("title"):
                    rm = ((v.get("rating") or {}).get("value") and str(v["rating"]["value"]) + "分") or \
                         ((v.get("new_ep") or {}).get("index_show")) or v.get("index_show") or v.get("badge") or "B站热榜"
                    out.append({"title": v["title"], "pic_url": _abs(v.get("cover") or ""),
                                "url": "bili__" + str(v["season_id"]), "desc": "哔哩哔哩",
                                "_sort": _parse_sort_time(v.get("index_show"), (v.get("new_ep") or {}).get("index_show"))})
        return out

    @staticmethod
    def _iqiyi_remark(it):
        ch = it.get("channelId", 0)
        try:
            ch = int(ch)
        except Exception:
            ch = 0
        latest = it.get("latestOrder") or 0
        total = it.get("videoCount") or 0
        if ch == 1:
            return (str(it.get("score")) + "分") if it.get("score") else ""
        if ch == 6:
            return it.get("period") or ""
        if latest and total:
            return (str(latest) + "集全") if int(latest) == int(total) else ("%s/%s集" % (latest, total))
        if latest:
            return "更新至 %s集" % latest
        if total:
            return "共%s集" % total
        return it.get("focus") or it.get("subtitle") or ""

    # ---------- 搜索 ----------
    def searchContent(self, key, quick=False, pg=1):
        try:
            items = self._search(key)
            cards = [_card(x) for x in items]

            _warm_details(self, cards)
            return {"list": cards}
        except Exception as e:
            _log("search", e)
            return {"list": []}

    def _search(self, kw):
        reqs = []
        # mgtv
        reqs.append(("mgtv", self._mgtv_search_req(kw)))
        # bili 7/8
        reqs.append(("bili7", self._bili_search_req(kw, 7)))
        reqs.append(("bili8", self._bili_search_req(kw, 8)))
        # qq
        qq_body = {"version": "25042201", "clientType": 1, "filterValue": "",
                   "uuid": "B1E50847-D25F-4C4B-BBA0-36F0093487F6", "retry": 0, "query": kw,
                   "pagenum": 0, "isPrefetch": True, "pagesize": 30, "queryFrom": 0,
                   "searchDatakey": "", "transInfo": "", "isneedQc": True, "preQid": "", "adClientInfo": "",
                   "extraInfo": {"isNewMarkLabel": "1", "multi_terminal_pc": "1", "themeType": "1", "sugRelatedIds": "{}", "appVersion": ""}}
        qq_h = {"User-Agent": PC_UA, "Content-Type": "application/json", "origin": "https://v.qq.com", "referer": "https://v.qq.com/"}
        reqs.append(("qq", ("https://pbaccess.video.qq.com/trpc.videosearch.mobile_search.MultiTerminalSearch/MbSearch?vplatform=2", qq_h, qq_body, True, "POST")))
        # iqiyi
        reqs.append(("iqiyi", ("https://search.video.iqiyi.com/o?if=html5&key=" + urllib.parse.quote(kw) + "&pageNum=1&pos=1&pageSize=12&site=iqiyi", {"User-Agent": PC_UA}, None, False, "GET")))  # pageSize=12：响应约0.9MB，低于 Skulpt json 2MB 上限
        # 优酷搜索
        reqs.append(("youku", (YK_SEARCH + "/api/search?pg=1&keyword=" + urllib.parse.quote(kw), YK_HEADERS, None, False, "GET")))

        htmls = self._batch([r[1] for r in reqs])
        resp = {r[0]: h for r, h in zip(reqs, htmls)}
        all_items = []
        # 芒果
        try:
            j = json.loads(resp.get("mgtv", ""))
            for d in ((j.get("data") or {}).get("contents") or []):
                d0 = d.get("data")
                if not isinstance(d0, dict) or isinstance(d0, list):
                    continue
                cards = d0.get("yearList") or [d0]
                for it in cards:
                    title = _clean(it.get("hitTitle") or it.get("title") or "")
                    if not title or not self._is_main(title):
                        continue
                    page_url = ""
                    src = (it.get("sourceList") or [None])[0]
                    if src:
                        if src.get("source") != "imgo":
                            continue
                        page_url = src.get("url") or ""
                        vid = str(src.get("vid") or "")
                    else:
                        vid = str(it.get("vid") or "")
                    if "/s/" in page_url:
                        continue
                    if not vid:
                        m = re.search(r"/b/\d+/(\d+)\.html", page_url)
                        if m:
                            vid = m.group(1)
                    if vid:
                        all_items.append({"title": title, "pic_url": _abs(it.get("pic") or ""),
                                          "url": "mgtv__" + vid, "desc": "芒果"})
        except Exception as e:
            _log("mgtv search", e)
        # B站
        try:
            seen = set()
            for tag in ("bili7", "bili8"):
                j = json.loads(resp.get(tag, ""))
                items = ((j.get("data") or {}).get("items")) or [] if (j.get("code") == 0) else []
                for v in items:
                    aid = v.get("season_id")
                    if not aid:
                        continue
                    aid = str(aid).strip()
                    if aid in seen:
                        continue
                    seen.add(aid)
                    title = _clean(re.sub(r"<[^>]+>", "", v.get("title") or ""))
                    if not title:
                        continue
                    rm = (v.get("new_ep") or {}).get("index_show") or v.get("index_show") or v.get("styles") or v.get("badge") or v.get("season_type_name") or ""
                    all_items.append({"title": title, "pic_url": _abs(v.get("cover") or ""),
                                      "url": "bili__" + aid, "desc": "哔哩哔哩"})
        except Exception as e:
            _log("bili search", e)
        # 腾讯
        try:
            j = json.loads(resp.get("qq", ""))
            d = j.get("data") or {}
            items = ((d.get("normalList") or {}).get("itemList") or [])[:]
            for box in (d.get("areaBoxList") or []):
                items += (box.get("itemList") or [])
            for it in items:
                vi = it.get("videoInfo") or {}
                cid = (it.get("doc") or {}).get("id") or vi.get("cid") or vi.get("coverId") or ""
                title = _clean(vi.get("title") or "")
                if not cid or not title or "<" in title or ">" in title:
                    continue
                if not self._is_main(title):
                    continue
                vt = vi.get("viewType")
                if vt not in (1, 25):
                    continue
                all_items.append({"title": title, "pic_url": _abs(vi.get("imgUrl") or vi.get("pic") or ""),
                                  "url": "qq__" + str(cid), "desc": "腾讯视频"})
        except Exception as e:
            _log("qq search", e)
        # 爱奇艺
        try:
            j = json.loads(resp.get("iqiyi", ""))
            valid = ["电影", "电视剧", "综艺", "动漫", "纪录片", "少儿", "短剧", "漫剧"]
            for doc in ((j.get("data") or {}).get("docinfos") or []):
                album = doc.get("albumDocInfo") or {}
                title = _clean(album.get("albumTitle") or "")
                aid = album.get("albumId") or ""
                ch = album.get("channel") or ""
                if not title or not aid or not self._is_main(title):
                    continue
                if not any(c in ch for c in valid):
                    continue
                all_items.append({"title": title, "pic_url": _abs(album.get("albumVImage") or ""),
                                  "url": "iqiyi__" + str(aid), "desc": "爱奇艺"})
        except Exception as e:
            _log("iqiyi search", e)
        # 优酷搜索
        try:
            j = json.loads(resp.get("youku", ""))
            for i in (j.get("pageComponentList") or []):
                cd = i.get("commonData") or {}
                sid = cd.get("showId") or cd.get("realShowId")
                if not sid:
                    continue
                title = _clean((cd.get("titleDTO") or {}).get("displayName") or "")
                if not title or not self._is_main(title):
                    continue
                pic = (cd.get("posterDTO") or {}).get("vThumbUrl") or ""
                all_items.append({"title": title, "pic_url": _abs(pic),
                                  "url": "youku__" + str(sid), "desc": "优酷视频",
                                  "remark": _clean(cd.get("updateNotice") or cd.get("feature") or "")})
        except Exception as e:
            _log("youku search", e)
        return self._merge_search(all_items, kw)

    @staticmethod
    def _is_main(title):
        if not title or "《" in title or "》" in title:
            return False
        kws = ["预告", "花絮", "片花", "剪辑", "片段", "解说", "速看", "速通", "合集", "精彩", "集锦",
               "盘点", "回顾", "MV", "主题曲", "插曲", "彩蛋", "特辑", "独家", "专访", "纯享", "幕后",
               "宣传", "反应", "reaction", "名场面", "抢先看", "评测", "cut", "CUT", "音频", "解读",
               "路透", "曝光", "造型", "片场"]
        return not any(k in title for k in kws)

    @staticmethod
    def _iqiyi_search_remark(album):
        latest = album.get("latestOrder") or 0
        total = album.get("videoCount") or album.get("itemTotalNumber") or 0
        if latest and total:
            return (str(latest) + "集全") if int(latest) == int(total) else ("%s/%s集" % (latest, total))
        if latest:
            return "更新至 %s集" % latest
        if total:
            return "共%s集" % total
        return album.get("period") or album.get("focus") or album.get("albumSubtitle") or ""

    def _merge_search(self, items, kw):
        nk = _norm_title(kw)
        def score(t):
            nt = _norm_title(t)
            if not nt:
                return 0
            if nt == nk:
                return 100
            if nt.startswith(nk):
                return 80
            if nk in nt:
                return 60
            return 0
        filtered = []
        for it in items:
            t = _clean(it.get("title"))
            if len(t) < 2 or "<" in t or ">" in t or score(t) == 0:
                continue
            it["title"] = t
            filtered.append(it)
        def keyfn(it):
            pf = str(it.get("url", "")).split("__")[0]
            return (-score(it.get("title")), PRIORITY.get(pf, 99))
        filtered.sort(key=keyfn)
        return filtered

    def _mgtv_search_req(self, kw):
        salt = "xHAa3YZflWLogZUOzl"
        params = {"allowedRC": "1", "src": "mgtv", "did": "cf03b95969454cb6bcb388762459354d",
                  "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                  "signVersion": "1", "signNonce": uuid_hex(), "q": kw,
                  "pn": "1", "pc": "10", "corr": "1", "_support": "10000000"}
        keys = sorted(params)
        qs = "&".join(k + "=" + urllib.parse.quote(str(params[k]), safe="") for k in keys)
        sig = _md5(salt + qs + salt)
        return ("https://mobileso.bz.mgtv.com/pc/search/v2?" + qs + "&signature=" + sig,
                {"User-Agent": PC_UA, "Referer": "https://www.mgtv.com"}, None, False, "GET")

    def _bili_search_req(self, kw, t):
        bak, bsc = "1d8b6e7d45233436", "560c52ccd288fed045859ed18bffd973"
        p = {"appkey": bak, "build": "7000300", "keyword": kw, "mobi_app": "android",
             "pagesize": 20, "pn": 1, "ts": int(time.time()), "type": t}
        ks = sorted(p)
        raw = "&".join(k + "=" + str(p[k]) for k in ks)
        sg = _md5(raw + bsc)
        enc = "&".join(k + "=" + urllib.parse.quote_plus(str(p[k])) for k in ks)
        return ("https://app.bilibili.com/x/v2/search/type?" + enc + "&sign=" + sg,
                {"User-Agent": PC_UA, "Referer": "https://www.bilibili.com"}, None, False, "GET")

    # ---------- 详情（缓存命中直接返回 → 预热中短暂等待 → 自己构建写缓存） ----------
    def detailContent(self, ids):
        if isinstance(ids, str):
            arr = [ids]
        elif isinstance(ids, (list, tuple)):
            arr = list(ids)
        else:
            arr = [str(ids)]
        out = []
        for id_ in arr[:1]:
            vid = str(id_)

            if vid.startswith("木偶@") or vid.startswith("muou@"):
                try:
                    out.append(_muou().detailContent([vid])["list"][0])
                except Exception as e:
                    _log("muou detail", e)
                    out.append({"vod_id": vid, "vod_name": "", "vod_play_from": "", "vod_play_url": "", "vod_remarks": "木偶详情解析失败:" + str(e)[:40]})
                continue

            hit = _detail_get(vid)
            if hit:
                out.append(hit)
                continue

            with _detail_lock:
                warming = vid in _warming
            if warming:
                deadline = time.time() + 6
                while time.time() < deadline:
                    time.sleep(0.1)
                    hit = _detail_get(vid)
                    if hit:
                        out.append(hit)
                        break
                    with _detail_lock:
                        if vid not in _warming:
                            break   
                if hit:
                    continue

            try:
                info = self._detail(vid)
                if info and info.get("vod_name"):
                    _detail_put(vid, info)
                out.append(info)
            except Exception as e:
                _log("detail", e)
                pf, vid2 = self._split_id(vid)
                out.append({"vod_id": vid, "vod_name": "", "vod_play_from": _play_from(pf), "vod_play_url": "", "vod_remarks": "详情解析失败:" + str(e)[:40]})
        return {"list": out}

    @staticmethod
    def _split_id(sid):
        if "__" in sid:
            p, v = sid.split("__", 1)
            return p, v
        return "", sid

    def _detail(self, sid, pool=None):

        pf, vid = self._split_id(sid)
        d = []
        info = {"vod_id": sid, "vod_name": "", "vod_pic": "", "vod_content": "",
                "type_name": "", "vod_area": "", "vod_year": "", "vod_actor": "", "vod_director": "",
                "vod_play_from": _play_from(pf), "vod_remarks": ""}
        method = {"qq": self._detail_qq, "mgtv": self._detail_mgtv,
                  "bili": self._detail_bili, "iqiyi": self._detail_iqiyi,
                  "youku": self._detail_youku}.get(pf)
        if method:
            info, d = method(vid, info)
        info["vod_play_from"] = _play_from(pf)
        info["vod_play_url"] = "#".join("%s$%s" % (t, u) for t, u in d if u)

        try:
            _attach_all(info, pool=pool)
        except Exception as e:
            _log("attach_all", e)
        return info

    def _detail_qq(self, vid, info):
        j = self.http.json("https://node.video.qq.com/x/api/float_vinfo2?cid=" + vid,
                           {"User-Agent": PC_UA})
        c = j.get("c") or {}
        info["vod_name"] = c.get("title") or ""
        info["vod_pic"] = _abs(c.get("pic") or "")
        info["vod_year"] = str(c.get("year") or "")
        info["vod_content"] = (c.get("description") or "").replace("\r\n", "\n").strip()
        info["vod_actor"] = ",".join(["/".join(x) if isinstance(x, list) else str(x) for x in (j.get("nam") or [])])
        info["type_name"] = ",".join(["/".join(x) if isinstance(x, list) else str(x) for x in (j.get("typ") or [])])
        vids = c.get("video_ids") or []
        d = []
        if len(vids) == 1:
            d.append(("在线播放", "https://v.qq.com/x/cover/%s/%s.html" % (vid, vids[0])))
        elif len(vids) > 1:
            for i in range(0, len(vids), 30):
                batch = vids[i:i + 30]
                try:
                    u = "https://union.video.qq.com/fcgi-bin/data?otype=json&tid=1804&appid=20001238&appkey=6c03bbe9658448a4&union_platform=1&idlist=" + ",".join(batch)
                    txt = self.http.get(u, {"User-Agent": PC_UA})
                    m = re.search(r"QZOutputJson\s*=\s*(\{.*?\})\s*;?\s*$", txt, 16)
                    if not m:
                        m = re.search(r"QZOutputJson\s*=\s*(\{.*\})", txt, 16)
                    if m:
                        jj = json.loads(m.group(1))
                        for res in (jj.get("results") or []):
                            f = res.get("fields") or {}
                            cat = json.dumps(f.get("category_map") or [], ensure_ascii=False)
                            if "预告" in cat or "花絮" in cat:
                                continue
                            url = "https://v.qq.com/x/cover/%s/%s.html" % (vid, f.get("vid"))
                            d.append((f.get("c_title_output") or f.get("title") or "正片", url))
                except Exception as e:
                    _log("qq batch", e)
        if not d:
            for v in vids[:200]:
                d.append(("在线播放", "https://v.qq.com/x/cover/%s/%s.html" % (vid, v)))
        return info, d

    def _detail_mgtv(self, vid, info):
        h = {"User-Agent": MOBILE_UA, "Referer": "https://www.mgtv.com"}
        eps, total_page = [], 1
        try:
            j = self.http.json("https://pcweb.api.mgtv.com/episode/list?page=1&size=50&video_id=" + vid, h)
            data = j.get("data") or {}
            eps = data.get("list") or []
            total_page = data.get("total_page") or 1
        except Exception:
            pass
        detail_html = ""
        if not eps:

            try:
                ah = self.http.get("https://www.mgtv.com/b/" + vid + "/", {"User-Agent": PC_UA, "Referer": "https://www.mgtv.com"})
                m = re.search(r"/b/\d+/(\d+)\.html", ah)
                real = m.group(1) if m else ""
                if real:
                    j = self.http.json("https://pcweb.api.mgtv.com/episode/list?page=1&size=50&video_id=" + real, h)
                    data = j.get("data") or {}
                    eps = data.get("list") or []
                    total_page = data.get("total_page") or 1
                detail_html = ah
            except Exception:
                pass
        for p in range(2, min(int(total_page or 1), 40) + 1):
            try:
                j = self.http.json("https://pcweb.api.mgtv.com/episode/list?page=%d&size=50&video_id=%s" % (p, vid), h)
                eps += ((j.get("data") or {}).get("list") or [])
            except Exception:
                break

        pc_h = {"User-Agent": PC_UA, "Referer": "https://www.mgtv.com"}
        if eps:
            try:
                ourl = eps[0].get("url") or ""
                if ourl and not ourl.startswith("http"):
                    ourl = "https://www.mgtv.com" + ourl
                if ourl:
                    detail_html = self.http.get(ourl, pc_h)
                    if "__NUXT__" not in detail_html:

                        vid0 = eps[0].get("video_id") or ""
                        sm = re.search(r"/b/(\d+)/", ourl)
                        if sm and vid0:
                            alt = "https://www.mgtv.com/b/%s/%s.html" % (sm.group(1), vid0)
                            ah = self.http.get(alt, pc_h)
                            if "__NUXT__" in ah:
                                detail_html = ah
            except Exception:
                pass
        if detail_html:
            m = re.search(r"<title>([^<]+)</title>", detail_html)
            if m:
                t = m.group(1)

                t = re.sub(r"\s*第\d+集.*$", "", t)
                t = re.sub(r"\s*[-_]\s*(电影|电视剧|综艺|动漫|纪录片|少儿)[-_].*$", "", t)
                t = re.sub(r"\s*[-_]\s*(最新高清视频|高清完整版|在线观看|芒果TV|湖南卫视).*$", "", t)
                t = re.sub(r"\s*[-_]\s*芒果TV.*$", "", t).strip()
                if t and "芒果TV" not in t and "302" not in t and "Found" not in t:
                    info["vod_name"] = t
            m = re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)', detail_html, 2)
            if m:
                info["vod_pic"] = _abs(m.group(1))
            try:
                i = detail_html.find("__NUXT__")
                if i >= 0:
                    nuxt = detail_html[i:]
                    # 地区
                    a = re.search(r'area:"([^"]+)"', nuxt)
                    if a:
                        info["vod_area"] = a.group(1)
                    # 年份（releaseTime）
                    rt = re.search(r'releaseTime:"(\d{4})', nuxt)
                    if rt:
                        info["vod_year"] = rt.group(1)
                    # 类型：kind:"奇幻\u002F剧情"
                    kd = re.search(r'kind:"((?:[^"\\]|\\.)*)"', nuxt)
                    if kd:
                        types = kd.group(1).replace("\\u002F", "/").replace("\\/", "/")
                        info["type_name"] = types

                    actors = []
                    for m1 in re.finditer(r"\|(\d+),([^|,]{2,20}),(\d+)\|", nuxt):
                        name, tp = m1.group(2).strip(), m1.group(3)
                        if tp == "1" and re.search(r"[\u4e00-\u9fff]", name) and name not in actors:
                            actors.append(name)
                    if actors:
                        info["vod_actor"] = ",".join(actors[:12])

                    best = ""
                    for s in re.findall(r'"([^"\\]{20,300})"', nuxt):
                        if not re.search(r"[\u4e00-\u9fff]", s):
                            continue
                        if any(k in s for k in ("我在@", "芒果TV 看", "http", "\\u", "|", "\\\\")):
                            continue

                        if "第" in s and "集" in s and len(s) < 40:
                            continue
                        if len(s) > len(best):
                            best = s
                    if best:
                        info["vod_content"] = best.replace("\\u002F", "/").replace('\\"', '"')
            except Exception:
                pass

            if not info.get("vod_actor"):
                try:
                    m2 = re.search(r'application/ld\+json[^>]*>(\[.*?\])</script>', detail_html, 16)
                    if m2:
                        ld = json.loads(m2.group(1))
                        for node in ld:
                            kw = node.get("keywords") or ""
                            if kw:
                                names = [x.strip() for x in kw.split(",") if re.search(r"[\u4e00-\u9fff]", x) and "芒果" not in x]
                                if names:
                                    info["vod_actor"] = ",".join(names[:12])
                            if node.get("description") and not info.get("vod_content"):
                                info["vod_content"] = node["description"]
                except Exception:
                    pass
        if not info["vod_name"] and eps:
            info["vod_name"] = re.sub(r"\s*第\d+集.*$", "", eps[0].get("t3") or "").strip()
        if not info["vod_pic"] and eps:
            info["vod_pic"] = _abs(eps[0].get("img") or "")
        d = []
        for ep in eps:
            if str(ep.get("isIntact")) == "1" and ep.get("url"):
                u = ep["url"]
                if not u.startswith("http"):
                    u = "https://www.mgtv.com" + u
                d.append((ep.get("t4") or ep.get("t2") or "正片", u))
        return info, d

    def _detail_bili(self, vid, info):
        j = self.http.json("https://api.bilibili.com/pgc/view/web/season?season_id=" + vid,
                           {"User-Agent": PC_UA, "Referer": "https://www.bilibili.com"})
        res = j.get("result") or {}
        info["vod_name"] = res.get("title") or ""
        info["vod_pic"] = _abs(res.get("cover") or "")
        info["type_name"] = ",".join([x.get("name", "") for x in (res.get("styles") or []) if isinstance(x, dict)])
        info["vod_area"] = ",".join([x.get("name", "") for x in (res.get("areas") or []) if isinstance(x, dict)])
        info["vod_actor"] = (res.get("actors") or "").replace("\n", " ").strip()
        info["vod_content"] = (res.get("evaluate") or "").strip()
        staff = (res.get("staff") or "").split("\n")
        for ln in staff:
            if "导演" in ln and ":" in ln:
                info["vod_director"] = ln.split(":", 1)[1].strip()
        pt = ((res.get("publish") or {}).get("pub_time")) or ""
        if pt:
            info["vod_year"] = str(pt)[:4]
        d = []
        for ep in (res.get("episodes") or []):
            badge = ep.get("badge") or ""
            if ep.get("section_type") == 1 or ep.get("badge_type") == 1 or "预告" in badge:
                continue
            title = ((ep.get("title") or "") + " " + (ep.get("long_title") or "")).strip()
            if ep.get("link"):
                d.append((title, ep["link"]))
        return info, d

    def _detail_iqiyi(self, vid, info):
        u = "https://pcw-api.iqiyi.com/video/video/videoinfowithuser/%s?agent_type=1&authcookie=&subkey=%s&subscribe=1" % (vid, vid)
        j = self.http.json(u, {"User-Agent": PC_UA})
        data = j.get("data") or {}
        info["vod_name"] = data.get("name") or ""
        info["vod_pic"] = _abs(data.get("imageUrl") or "")
        info["vod_content"] = (data.get("description") or "").strip()
        info["vod_year"] = str(data.get("period") or "")[:4]
        people = data.get("people") or {}
        info["vod_actor"] = " ".join([x.get("name", "") for x in (people.get("main_charactor") or []) if isinstance(x, dict)])
        info["vod_director"] = " ".join([x.get("name", "") for x in (people.get("director") or []) if isinstance(x, dict)])
        AREA = ["中国大陆", "中国香港", "中国台湾", "美国", "日本", "韩国", "英国", "法国", "德国", "泰国", "印度", "加拿大", "欧美", "海外", "内地", "丹麦", "俄罗斯"]
        BAD = ["普通话", "粤语", "英语", "日语", "韩语", "院线", "网络电影", "独播", "VIP", "付费"]
        types, areas = [], []
        for cat in (data.get("categories") or []):
            nm = str(cat.get("name") or "") if isinstance(cat, dict) else str(cat)
            if any(nm == w for w in AREA):
                areas.append("中国大陆" if nm == "内地" else nm)
            elif any(nm == w for w in BAD):
                continue
            else:
                types.append(nm)
        info["type_name"] = ",".join(types)
        info["vod_area"] = ",".join(areas)
        ch = data.get("channelId") or 0
        try:
            ch = int(ch)
        except Exception:
            ch = 0
        album = data.get("albumId") or vid
        plays = []
        if ch in (1, 5):
            plays = [(data.get("shortTitle") or "正片", data.get("playUrl"))]
        elif ch == 6:
            qs = str(data.get("period") or "").split("-")[0]
            try:
                lj = self.http.json("https://pcw-api.iqiyi.com/album/source/svlistinfo?cid=6&sourceid=%s&timelist=%s" % (album, qs), {"User-Agent": PC_UA})
                pd = (lj.get("data") or {})
                for it in (pd.get(qs) or []):
                    plays.append((it.get("shortTitle") or "正片", it.get("playUrl")))
            except Exception:
                pass
        else:
            try:
                base = "https://pcw-api.iqiyi.com/albums/album/avlistinfo?aid=%s&size=200&page=" % album
                lj = self.http.json(base + "1", {"User-Agent": PC_UA})
                ld = lj.get("data") or {}
                eps = ld.get("epsodelist") or []
                total = ld.get("total") or 0
                pages = min((int(total) + 199) // 200, 20) if total else 1
                for p in range(2, pages + 1):
                    try:
                        eps += ((self.http.json(base + str(p), {"User-Agent": PC_UA}).get("data") or {}).get("epsodelist") or [])
                    except Exception:
                        break
                plays = [(ep.get("shortTitle") or ("第%s集" % ep.get("order", "")), ep.get("playUrl")) for ep in eps]
            except Exception:
                pass
        d = []
        for title, url in plays:
            if url:
                if url.startswith("//"):
                    url = "https:" + url
                d.append((title or "正片", url))
        return info, d

    def _detail_youku(self, vid, info):

        try:
            txt = self.http.get(YK_VINFO + "/v_getvideo_info/?showId=" + vid,
                                {"User-Agent": YK_UA, "Referer": YK_HOST + "/"}, timeout=TIMEOUT)
            if txt.strip().startswith("{"):
                v = (json.loads(txt).get("data") or {})
                info["vod_name"] = v.get("title") or ""
                info["vod_pic"] = _abs(v.get("img") or v.get("vThumbUrl") or "")
                info["type_name"] = v.get("showVideotype") or ""
                info["vod_year"] = v.get("lastUpdate") or ""
                info["vod_remarks"] = v.get("rc_title") or ""
                info["vod_actor"] = v.get("_personNameStr") or ""
                info["vod_content"] = v.get("showdesc") or ""
                real_vid = v.get("vid") or ""
            else:

                _log("yk vinfo blocked")
                return info, []
        except Exception as e:
            _log("yk vinfo", e)
            return info, []
        if not real_vid:
            return info, []

        params = {"biz": "new_detail_web2", "videoId": real_vid, "scene": "web_page",
                  "componentVersion": "3", "ip": "", "debug": 0, "utdid": YK_UTDID,
                  "userId": 0, "platform": "pc", "nextSession": "", "gray": 0,
                  "source": "pcNoPrev", "showId": vid}
        try:
            sdata, index, extra = self._yk_getinfo(params)
            pdata = sdata.get("nodes") or []
            if index > len(pdata):
                batch_size = max(1, len(pdata))
                total_batches = ((index + batch_size - 1) // batch_size) - 1
                ssj = ((sdata.get("data") or {}).get("session") or {})
                try:
                    if isinstance(ssj, str):
                        ssj = json.loads(ssj)
                except Exception:
                    ssj = {}
                for batch in range(min(total_batches, 30)):
                    start = batch_size + 1 + batch * batch_size
                    end = min(start + batch_size - 1, index)
                    ns = dict(ssj)
                    ns.update({"itemStartStage": start, "itemEndStage": end})
                    cp = dict(params)
                    cp["nextSession"] = json.dumps(ns, ensure_ascii=False)
                    try:
                        r2, _, _ = self._yk_getinfo(cp)
                        pdata += (r2.get("nodes") or [])
                    except Exception:
                        break
            d = []
            for node in pdata:
                data = node.get("data") or {}
                act = data.get("action") or {}
                u = act.get("value") or ""
                if u:
                    d.append((data.get("title") or "正片", _abs(u)))
            return info, d
        except Exception as e:
            _log("yk detail", e)
            return info, []

    def _yk_getvinfo(self, params):
        body = {"ms_codes": "2019030100",
                "params": json.dumps(params, ensure_ascii=False),
                "system_info": '{"os":"iku","device":"iku","ver":"9.2.9","appPackageKey":"com.youku.iku","appPackageId":"pcweb"}'}
        d = self.http.yk_getdata(YK_ACS + "/h5/mtop.youku.columbus.gateway.new.execute/1.0/", body)
        okey = list((d.get("data") or {}).keys())[0]
        return ((d["data"][okey] or {}).get("data") or {})

    def _yk_getinfo(self, params):
        i = self._yk_getvinfo(params)
        nodes = i.get("nodes") or []
        jdata = nodes[0]["nodes"][3] if (len(nodes) > 0 and len(nodes[0].get("nodes") or []) > 3) else {}
        extra = ((i.get("data") or {}).get("extra") or {})
        index = extra.get("episodeTotal") or 0
        if extra.get("showCategory") in ("电影", "游戏"):
            jdata = nodes[0]["nodes"][4] if (len(nodes) > 0 and len(nodes[0].get("nodes") or []) > 4) else jdata
        try:
            index = int(index)
        except Exception:
            index = 0
        return jdata, index, extra

    # ---------- 播放 ----------
    def playerContent(self, flag, id, vipFlags=None):
        result = {"parse": 0, "playUrl": "", "url": "", "header": {"User-Agent": ANDROID_UA}}
        raw = id[0] if isinstance(id, (list, tuple)) and id else id
        raw = str(raw or "")
        tail = raw.split("$", 1)[1] if "$" in raw else raw


        try:
            if tail.startswith(PG_TOKEN):
                url, headers = _pg_play(tail[len(PG_TOKEN):])
                if url:
                    if not _ht_is_video(url):

                        if _fc_need(url):
                            got = fc_parse(url)
                            if got:
                                return {"parse": 0, "playUrl": "", "url": got,
                                        "header": {"User-Agent": "Mozilla/5.0"}}
                        return {"parse": 1, "playUrl": "", "url": url, "header": {}}
                    return {"parse": 0, "playUrl": "", "url": url, "header": dict(headers or {})}
                return {"parse": 0, "playUrl": "", "url": "", "msg": "小苹果·真蓝光4K取流失败，请切换其他线路"}
            if tail.startswith(HT_TOKEN):
                url, headers = _ht_play(tail[len(HT_TOKEN):])
                if url:
                    return {"parse": 0, "playUrl": "", "url": url, "header": dict(headers or {})}
                return {"parse": 0, "playUrl": "", "url": "", "msg": "河豚·蓝光4K解析失败，请切换其他线路"}
            if tail.startswith(SZ_TOKEN):
                r = tail[len(SZ_TOKEN):]
                r = r.split("|", 1)[1] if "|" in r else r
                return _sz_play(r)
            if tail.startswith(DD_TOKEN):
                return _dd_play(tail[len(DD_TOKEN):])
            if tail.startswith(KAV_TOKEN):
                return _kav_play(tail[len(KAV_TOKEN):])
            if tail.startswith(KJ_TOKEN):
                url, headers = _kj_play(tail[len(KJ_TOKEN):])
                if url:
                    return {"parse": 0, "playUrl": "", "url": url, "header": dict(headers or {})}
                return {"parse": 0, "playUrl": "", "url": "", "msg": "看剧·专享4K取流失败，请切换其他线路"}
            if tail.startswith(HY_TOKEN):
                url, headers = _hy_play(tail[len(HY_TOKEN):])
                if url:
                    if not _ht_is_video(url):

                        if _fc_need(url):
                            got = fc_parse(url)
                            if got:
                                return {"parse": 0, "playUrl": "", "url": got,
                                        "header": {"User-Agent": "Mozilla/5.0"}}
                        return {"parse": 1, "playUrl": "", "url": url, "header": {}}
                    return {"parse": 0, "playUrl": "", "url": url, "header": dict(headers or {})}
                return {"parse": 0, "playUrl": "", "url": "", "msg": "华谊4K取流失败，请切换其他线路"}
            if tail.startswith(JZ_TOKEN):
                url, headers = _jz_play(tail[len(JZ_TOKEN):])
                if url:
                    if not _ht_is_video(url):
                        if _fc_need(url):
                            got = fc_parse(url)
                            if got:
                                return {"parse": 0, "playUrl": "", "url": got,
                                        "header": {"User-Agent": "Mozilla/5.0"}}
                        return {"parse": 1, "playUrl": "", "url": url, "header": {}}
                    return {"parse": 0, "playUrl": "", "url": url, "header": dict(headers or {})}
                return {"parse": 0, "playUrl": "", "url": "", "msg": "橘汁4K取流失败，请切换其他线路"}
            if tail.startswith(DYLS_TOKEN):
                return _dyls_play(tail)
        except Exception as e:
            _log("plug play", e)
            return {"parse": 0, "playUrl": "", "url": "", "msg": "外挂线路取流异常，请切换其他线路"}


        if tail.startswith(("Q~", "F~", "L~", "Y~")) or (
                "+" in tail and "@" not in tail and not tail.startswith(("http://", "https://"))):
            try:
                return _muou().playerContent(flag, tail, vipFlags)
            except Exception as e:
                _log("muou play", e)
                return {"parse": 0, "playUrl": "", "url": "", "msg": "木偶线路取流异常，请重试或换集"}


        play_url = tail
        is_plain_url = play_url.startswith(("http://", "https://"))

        if is_plain_url and _fc_need(play_url):
            got = fc_parse(play_url)
            if got:
                return {"parse": 0, "playUrl": "", "url": got,
                        "header": {"User-Agent": "Mozilla/5.0"}}

            return {"parse": 1, "playUrl": "", "url": play_url,
                    "header": {"User-Agent": ANDROID_UA}}

        return {"parse": 1, "playUrl": "", "url": play_url,
                "header": {"User-Agent": ANDROID_UA}}

    def localProxy(self, param):
        return None

    def isVideoFormat(self, url):
        return None

    def manualVideoCheck(self):
        return None

    def destroy(self):
        return None


def uuid_hex():
    try:
        import uuid
        return uuid.uuid4().hex
    except Exception:
        return "%032x" % int(time.time() * 1000)


# ---------------- 本机自测 ----------------
if False:
    sp = Spider()
    sp.init("")
    t0 = time.time()
    home = sp.homeContent(True)
    print("分类:", [c["type_name"] for c in home["class"]])
    hv = home.get("list", [])
    print("首页推荐:", len(hv), "| %.1fs" % (time.time() - t0))
    if hv:
        print("  示例:", hv[0]["vod_name"], hv[0]["vod_pic"][:50])
    for tid, name in CATEGORIES[:3]:
        c = sp.categoryContent(tid, 1, True, {})
        print("  %-6s %d 条" % (name, len(c["list"])), c["list"][0]["vod_name"] if c["list"] else "")
    sea = sp.searchContent("庆余年", False, 1)
    print("搜索庆余年:", len(sea["list"]), [x["vod_name"] for x in sea["list"][:3]])
    if sea["list"]:
        target = sea["list"][0]["vod_id"]
        det = sp.detailContent([target])["list"][0]
        print("详情:", target, "|", det.get("vod_name"), "| 集数:", len(det.get("vod_play_url", "").split("#")))
        eps = det.get("vod_play_url", "").split("#")
        if eps and eps[0]:
            code = eps[0].split("$", 1)[-1]
            p = sp.playerContent("", code, [])
            print("播放: parse=%d | %s" % (p["parse"], (p["url"] or "")[:90]))


# ---------------- 模块级转发 ----------------
_sp = None


def _ins():
    global _sp
    if _sp is None:
        _sp = Spider()
        _sp.init("")
    return _sp


def getName():
    return _ins().getName()


def init(extend=""):
    return _ins().init(extend)


def homeContent(filter=False):
    return _ins().homeContent(filter)


def homeVideoContent():
    return _ins().homeVideoContent()


def categoryContent(tid, pg=1, filter=False, extend=None):
    return _ins().categoryContent(tid, pg, filter, extend)


def detailContent(ids):
    return _ins().detailContent(ids)


def searchContent(key, quick=False, pg=1):
    return _ins().searchContent(key, quick, pg)


def playerContent(flag="", id="", vipFlags=None):
    return _ins().playerContent(flag, id, vipFlags)


def localProxy(param):
    return _ins().localProxy(param)


def isVideoFormat(url):
    return _ins().isVideoFormat(url)


def manualVideoCheck():
    return _ins().manualVideoCheck()


def destroy():
    return None
