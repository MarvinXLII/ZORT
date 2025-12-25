import struct
import yaml
from utility import Byte
from .type_base import Type


class Float(Type):
    yaml_tag = '!Float'

    def __init__(self):
        super(Float, self).__init__()

    @Type.value.setter
    def value(self, v):
        v = float(v)
        assert v == struct.unpack("<f", struct.pack("<f", v))[0]
        self._value = v

    def unpack(self, data):
        self._addr = data.tell()
        self._vanilla = data.vanilla
        key = data.read_uint8()
        assert key == 0xCA
        self._value = data.read_float()

    def build(self):
        assert self._value == struct.unpack("<f", struct.pack("<f", self._value))[0]
        data = bytearray()
        data += Byte.get_uint8(0xCA)
        data += Byte.get_float(self._value)
        return data

    def __hash__(self):
        return hash(self._value)

    def __eq__(self, other):
        if self._value != other._value:
            return False
        return True

def representor_float(dumper, data):
    return dumper.represent_scalar(Float.yaml_tag, str(data._value))

def constructor_float(loader, data):
    scalar = loader.construct_scalar(data)
    obj = Float()
    obj.value = float(scalar)
    return obj

yaml.add_representer(Float, representor_float)
yaml.SafeLoader.add_constructor(Float.yaml_tag, constructor_float)
