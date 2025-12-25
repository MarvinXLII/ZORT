import struct
import yaml
from utility import Byte
from .type_base import Type


class Map(Type):
    yaml_tag = '!Map'

    def __init__(self):
        super(Map, self).__init__()
        self._count = 0

    @Type.value.setter
    def value(self, v):
        self._count = len(v)
        assert self._count <= 0xFFFF
        self._value = v

    def unpack(self, data):
        self._addr = data.tell()
        self._vanilla = data.vanilla
        key = data.read_uint8()
        if 0x80 <= key <= 0x8F:
            self._count = key & 0x0F
        elif key == 0xDE:
            self._count = data.read_uint16()
        else:
            sys.exit('Map not setup for key', hex(key))
        self._value = dict()
        return self._count

    def append(self, k, v):
        assert len(self._value) < self._count
        self._value[k] = v

    def build(self):
        assert len(self._value) <= 0xFFFF
        data = bytearray()
        if self._count <= 0x0F:
            key = 0x80 + len(self._value)
            data += Byte.get_uint8(key)
        elif self._count <= 0xFFFF:
            data += Byte.get_uint8(0xDE)
            data += Byte.get_uint16(self._count)
        else:
            sys.exit('Build Map not setup for size', hex(self._count))
        for i, (k, v) in enumerate(self.value.items()):
            data += k.build()
            data += v.build()
        return data

    def __hash__(self):
        t = (hash((k, v)) for k, v in self._value.items())
        return hash(t)

    def __eq__(self, other):
        if len(self._value) != len(other._value):
            return False
        for k in self._value:
            if k not in other._value:
                return False
            if self._value[k] != other._value[k]:
                return False
        return True

def representor_map(dumper, data):
    # return dumper.represent_mapping(Map.yaml_tag, data._value)
    return dumper.represent_mapping('tag:yaml.org,2002:map', data._value)

def constructor_map(loader, data):
    mapping = loader.construct_mapping(data)
    obj = Map()
    obj.value = mapping
    return obj

yaml.add_representer(Map, representor_map)
yaml.SafeLoader.add_constructor('tag:yaml.org,2002:map', constructor_map)
# yaml.SafeLoader.add_constructor(Map.yaml_tag, constructor_map)



# class Map16(Type):
#     yaml_tag = '!Map16'

#     def __init__(self):
#         super(Map16, self).__init__()
#         self._count = 0

#     @Type.value.setter
#     def value(self, v):
#         self._count = len(v)
#         assert self._count <= 0xFFFF
#         self._value = v

#     def unpack(self, data):
#         self._addr = data.tell()
#         self._vanilla = data.vanilla
#         key = data.read_uint8()
#         assert key == 0xDE
#         self._count = data.read_uint16()
#         self._value = dict()
#         return self._count

#     def append(self, k, v):
#         assert len(self._value) < self._count
#         self._value[k] = v

#     def build(self):
#         assert len(self._value) <= 0xFFFF
#         key = 0xDE
#         data = bytearray()
#         data += Byte.get_uint8(key)
#         data += Byte.get_uint16(self._count)
#         for i, (k, v) in enumerate(self.value.items()):
#             data += k.build()
#             data += v.build()
#         return data

#     def __hash__(self):
#         t = (hash((k, v)) for k, v in self._value.items())
#         return hash(t)

#     def __eq__(self, other):
#         if len(self._value) != len(other._value):
#             return False
#         for k in self._value:
#             if k not in other._value:
#                 return False
#             if self._value[k] != other._value[k]:
#                 return False
#         return True

# def representor_map16(dumper, data):
#     return dumper.represent_mapping(Map16.yaml_tag, data._value)
#     # return dumper.represent_mapping('tag:yaml.org,2002:map', data._value)

# def constructor_map16(loader, data):
#     mapping = loader.construct_mapping(data)
#     obj = Map16()
#     obj.value = mapping
#     return obj

# yaml.add_representer(Map16, representor_map16)
# # yaml.SafeLoader.add_constructor('tag:yaml.org,2002:map', constructor_map)
# yaml.SafeLoader.add_constructor(Map16.yaml_tag, constructor_map16)
