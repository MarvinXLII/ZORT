import struct
import yaml
from utility import Byte
from .type_base import Type


class Bool(Type):
    yaml_tag = '!Bool'
    def __init__(self):
        super(Bool, self).__init__()

    @Type.value.setter
    def value(self, v):
        if isinstance(v, str):
            if v == 'True':
                v = True
            elif v == 'False':
                v = False
            else:
                sys.exit('Bool: only allow True or False')
        assert v is False or v is True
        self._value = v

    def unpack(self, data):
        self._addr = data.tell()
        self._vanilla = data.vanilla
        key = data.read_uint8()
        assert key == 0xC2 or key == 0xC3
        self._value = False if key == 0xC2 else True

    def build(self):
        assert self._value is False or self._value is True
        data = bytearray()
        if self._value is False:
            data += Byte.get_uint8(0xC2)
        else:
            assert self._value is True
            data += Byte.get_uint8(0xC3)
        return data

    def __hash__(self):
        return hash((self.__class__.__name__, self._value))

    def __eq__(self, other):
        if self._value != other._value:
            return False
        return True

def representor_bool(dumper, data):
    return dumper.represent_scalar(Bool.yaml_tag, str(data._value))

def constructor_bool(loader, data):
    scalar = loader.construct_scalar(data)
    obj = Bool()
    obj.value = True if scalar == 'True' else False
    return obj

yaml.add_representer(Bool, representor_bool)
yaml.SafeLoader.add_constructor(Bool.yaml_tag, constructor_bool)
