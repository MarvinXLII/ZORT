import os
import sys
import io
import struct
import hashlib


def calculate_hash(data):
    return hashlib.sha1(data).hexdigest()

# Required for pyinstaller
def get_filename(relative_path):
    if os.path.exists(relative_path):
        filename = relative_path
    else:
        base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        filename = os.path.join(base_path, relative_path)
    return filename


class Byte:
    @staticmethod
    def get_int8(value):
        return struct.pack(">b", value)

    @staticmethod
    def get_int8_le(value):
        return struct.pack("<b", value)

    @staticmethod
    def get_uint8(value):
        return struct.pack(">B", value)

    @staticmethod
    def get_uint8_le(value):
        return struct.pack("<B", value)

    @staticmethod
    def get_int16(value):
        return struct.pack(">h", value)

    @staticmethod
    def get_int16_le(value):
        return struct.pack("<h", value)

    @staticmethod
    def get_uint16(value):
        return struct.pack(">H", value)

    @staticmethod
    def get_uint16_le(value):
        return struct.pack("<H", value)

    @staticmethod
    def get_int32(value):
        return struct.pack(">l", value)

    @staticmethod
    def get_int32_le(value):
        return struct.pack("<l", value)

    @staticmethod
    def get_uint32(value):
        return struct.pack(">L", value)

    @staticmethod
    def get_uint32_le(value):
        return struct.pack("<L", value)

    @staticmethod
    def get_int64(value):
        return struct.pack(">q", value)

    @staticmethod
    def get_int64_le(value):
        return struct.pack("<q", value)

    @staticmethod
    def get_uint64(value):
        return struct.pack(">Q", value)

    @staticmethod
    def get_uint64_le(value):
        return struct.pack("<Q", value)

    @staticmethod
    def get_float(value):
        return struct.pack(">f", value)

    @staticmethod
    def get_float_le(value):
        return struct.pack("<f", value)

    @staticmethod
    def get_double(value):
        return struct.pack(">d", value)

    @staticmethod
    def get_double_le(value):
        return struct.pack("<d", value)

    @staticmethod
    def get_string_utf8(string):
        return string.encode()

    @staticmethod
    def get_string(string, nbytes=4, utf=None):
        tmp = string.encode()
        if not tmp.endswith(b'\x00'):
            tmp += b'\x00'
        for t in tmp:
            if t & 0x80:
                st = string.encode(encoding='UTF-16')[2:] + b'\x00\x00'
                size = Byte.get_int32_le(-int(len(st)/2))
                return size + st
        if nbytes == 4:
            return Byte.get_int32_le(len(tmp)) + tmp
        elif nbytes == 8:
            return Byte.get_int64_le(len(tmp)) + tmp
        else:
            sys.exit(f"Not setup for {nbytes} nbytes")

    @staticmethod
    def get_sha(sha):
        return sha.encode() + b'\x00'


class File(Byte):
    def __init__(self, data):
        self.data = io.BytesIO(data)
        self.size = len(data)
        self._sha = None
        self.vanilla = None
        self.is_patched = False

    def set_data(self, data):
        sha = calculate_hash(data)
        if self._sha is None:
            self.size = len(data)
            self.vanilla = bytearray(data)
            self._sha = sha
        elif sha == self._sha:
            return False
        self.data = io.BytesIO(data)
        return True

    def get_data(self):
        return bytearray(self.data.getbuffer())

    def tell(self):
        return self.data.tell()

    def seek(self, addr):
        self.data.seek(addr)

    def peek(self):
        addr = self.tell()
        value = self.read_uint8()
        self.seek(addr)
        return value

    def read_bytes(self, size=None):
        if size is None:
            return self.data.read()
        return self.data.read(size)

    def read_string(self, size=None):
        if size is None:
            size = self.read_int32_le()
        if size < 0:
            s = self.read_bytes(-size*2)
            return s.decode('utf-16')#[:-1]
        if size > 0:
            s = self.read_bytes(size)
            return s.decode('utf-8')#[:-1]
        return ''

    def read_int(self, size, signed):
        return int.from_bytes(self.data.read(size), byteorder='big', signed=signed)

    def read_int_le(self, size, signed):
        return int.from_bytes(self.data.read(size), byteorder='little', signed=signed)

    def read_int8(self):
        return self.read_int(1, True)

    def read_int16(self):
        return self.read_int(2, True)

    def read_int32(self):
        return self.read_int(4, True)

    def read_int64(self):
        return self.read_int(8, True)

    def read_int8_le(self):
        return self.read_int_le(1, True)

    def read_int16_le(self):
        return self.read_int_le(2, True)

    def read_int32_le(self):
        return self.read_int_le(4, True)

    def read_int64_le(self):
        return self.read_int_le(8, True)

    def read_uint8(self):
        return self.read_int(1, False)

    def read_uint16(self):
        return self.read_int(2, False)

    def read_uint32(self):
        return self.read_int(4, False)

    def read_uint64(self):
        return self.read_int(8, False)

    def read_uint8_le(self):
        return self.read_int_le(1, False)

    def read_uint16_le(self):
        return self.read_int_le(2, False)

    def read_uint32_le(self):
        return self.read_int_le(4, False)

    def read_uint64_le(self):
        return self.read_int_le(8, False)

    def read_float(self):
        return struct.unpack(">f", self.data.read(4))[0]

    def read_double(self):
        return struct.unpack(">d", self.data.read(8))[0]

    def read_sha(self):
        sha = self.read_bytes(0x20).decode()
        assert self.read_uint8() == 0
        return sha
