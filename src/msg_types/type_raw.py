import struct
import yaml
from utility import Byte
from .type_base import Type


class Raw(Type, str):
    yaml_tag = '!Raw'

    def __init__(self):
        super(Raw, self).__init__()
        self._size = 0
        self._freeze = False

    def set_freeze(self):
        assert not self._freeze
        self._freeze = True

    @Type.value.setter
    def value(self, v):
        assert self._freeze is False
        assert len(v) <= 0xFFFF
        self._value = v
        self._size = len(Byte.get_string_utf8(v))

    def unpack(self, data):
        self._addr = data.tell()
        self._vanilla = data.vanilla
        key = data.read_uint8()
        if 0xA0 <= key <= 0xBF:
            self._size = key & 0x1F
        elif key == 0xDA:
            self._size = data.read_uint16()
        else:
            sys.exit("Raw not setup for key", hex(key))
        self._value = data.read_string(size=self._size)

    def build(self):
        data = bytearray()
        if self._size <= 0x1F:
            key = 0xA0 + self._size
            assert key <= 0xBF
            data += Byte.get_uint8(key)
        elif self._size <= 0xFFFF:
            data += Byte.get_uint8(0xDA)
            data += Byte.get_uint16(self._size)
        else:
            sys.exit("Raw not setup for string length", hex(self._size))
        data += Byte.get_string_utf8(self._value)
        return data

    def __hash__(self):
        return hash((id(self), self._value))

    def __eq__(self, other):
        return True
        # if self._size != other._size:
        #     pudb.set_trace()
        #     return False
        # if self._value != other._value:
        #     pudb.set_trace()
        #     return False
        # return True


def representor_raw(dumper, data):
    return dumper.represent_scalar('tag:yaml.org,2002:str', data._value)

def constructor_raw(loader, data):
    scalar = loader.construct_scalar(data)
    obj = Raw()
    obj.value = scalar
    return obj

yaml.add_representer(Raw, representor_raw)
yaml.SafeLoader.add_constructor('tag:yaml.org,2002:str', constructor_raw)
