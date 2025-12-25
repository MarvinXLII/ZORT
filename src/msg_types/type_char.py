import struct
import yaml
from utility import Byte
from .type_base import Type


class Char(Type):
    yaml_tag = '!Char'

    def __init__(self):
        super(Char, self).__init__()

    @Type.value.setter
    def value(self, v):
        try:
            ord(v)
        except:
            sys.exit("EXPECTED A CHARACTER!")
        self._value = v

    def unpack(self, data):
        self._addr = data.tell()
        self._vanilla = data.vanilla
        key = data.read_uint8()
        assert key == 0xD9
        self._value = chr(data.read_uint8())

    def build(self):
        data = bytearray()
        data += Byte.get_uint8(0xD9)
        try:
            data += Byte.get_uint8(ord(v))
        except:
            sys.exit("EXPECTED A CHARACTER!")
        return data

    def __hash__(self):
        return hash(self._value)

    def __eq__(self, other):
        if self._value != other._value:
            return False
        return True

def representor_char(dumper, data):
    return dumper.represent_scalar(Char.yaml_tag, data._value)

def constructor_char(loader, data):
    scalar = loader.construct_scalar(data)
    obj = Char()
    obj.value = scalar
    return obj

yaml.add_representer(Char, representor_char)
yaml.SafeLoader.add_constructor(Char.yaml_tag, constructor_char)
