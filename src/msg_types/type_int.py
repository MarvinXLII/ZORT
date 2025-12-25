
import struct
import yaml
from utility import Byte
from .type_base import Type


class Int(Type):
    yaml_tag = '!Int'

    def __init__(self):
        super(Int, self).__init__()

    @Type.value.setter
    def value(self, v):
        v = int(v)
        assert -0x80000000 <= v <= 0x7FFFFFFF
        self._value = v

    def unpack(self, data):
        self._addr = data.tell()
        self._vanilla = data.vanilla
        key = data.read_uint8()
        if 0 <= key < 0x80:
            self._value = key
        elif 0xE0 <= key <= 0xFF:
            self._value = key - 0x100
            assert -32 <= self._value < 0
        elif key == 0xD1:
            self._value = data.read_int16()
        elif key == 0xD2:
            self._value = data.read_int32()
        else:
            sys.exit("Int not setup for key", hex(key))

    def build(self):
        data = bytearray()
        if -32 <= self.value < 0x80:
            data += Byte.get_int8(self.value)
        elif -0x8000 <= self.value <= 0x7FFF:
            data += Byte.get_uint8(0xD1)
            data += Byte.get_int16(self.value)
        elif -0x80000000 <= self.value <= 0x7FFFFFFF:
            data += Byte.get_uint8(0xD2)
            data += Byte.get_int32(self.value)
        else:
            sys.exit("building Int not setup for value", hex(self.value))
        return data

    def __hash__(self):
        return hash(self._value)

    def __eq__(self, other):
        if self._value != other._value:
            return False
        return True

def representor_int(dumper, data):
    return dumper.represent_scalar(Int.yaml_tag, str(data._value))

def constructor_int(loader, data):
    scalar = loader.construct_scalar(data)
    obj = Int()
    obj.value = int(scalar)
    return obj

yaml.add_representer(Int, representor_int)
yaml.SafeLoader.add_constructor(Int.yaml_tag, constructor_int)
