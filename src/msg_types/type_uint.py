import struct
import yaml
from utility import Byte
from .type_base import Type


class UInt(Type):
    yaml_tag = '!UInt'

    def __init__(self):
        super(UInt, self).__init__()

    @Type.value.setter
    def value(self, v):
        v = int(v)
        assert 0 <= v <= 0xFFFF
        self._value = v

    def unpack(self, data):
        self._addr = data.tell()
        self._vanilla = data.vanilla
        key = data.read_uint8()
        if key == 0xCC:
            self._value = data.read_uint8()
        elif key == 0xCD:
            self._value = data.read_uint16()
        else:
            sys.exit("UInt not setup for key", hex(key))


    def build(self):
        data = bytearray()
        if 0 <= self._value <= 0xFF:
            data += Byte.get_uint8(0xCC)
            data += Byte.get_uint8(self._value)
        elif 0 <= self._value <= 0xFFFF:
            data += Byte.get_uint8(0xCD)
            data += Byte.get_uint16(self._value)
        else:
            sys.exit("building UInt not setup for key", hex(self.value))
        return data

    def __hash__(self):
        return hash(self._value)

    def __eq__(self, other):
        if self._value != other._value:
            return False
        return True

def representor_uint(dumper, data):
    return dumper.represent_scalar(data.__class__.yaml_tag, str(data._value))

def constructor_uint(loader, data):
    scalar = loader.construct_scalar(data)
    obj = UInt()
    obj.value = int(scalar)
    return obj

yaml.add_representer(UInt, representor_uint)
yaml.SafeLoader.add_constructor(UInt.yaml_tag, constructor_uint)
