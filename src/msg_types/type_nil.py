import struct
import yaml
from utility import Byte
from .type_base import Type


class Nil(Type):
    yaml_tag = '!Nil'

    def __init__(self):
        super(Nil, self).__init__()
        self._value = 0

    @Type.value.setter
    def value(self, v):
        assert v == 0

    def unpack(self, data):
        self._addr = data.tell()
        self._vanilla = data.vanilla
        key = data.read_uint8()
        assert key == 0xC0

    def build(self):
        assert self._value == 0
        data = bytearray()
        data += Byte.get_uint8(0xC0)
        return data

    def __hash__(self):
        # TODO: should this be hash(id(self)) instead???
        # as is all will return 0
        return hash(self._value)

    def __eq__(self, other):
        if self._value != other._value:
            return False
        return True

def representor_nil(dumper, data):
    return dumper.represent_scalar(Nil.yaml_tag, data._value)

def constructor_nil(loader, data):
    scalar = loader.construct_scalar(data)
    obj = Nil()
    obj.value = scalar
    return obj

yaml.add_representer(Nil, representor_nil)
yaml.SafeLoader.add_constructor(Nil.yaml_tag, constructor_nil)
