import struct
import yaml
from utility import Byte
from .type_base import Type


class Array(Type):
    yaml_tag = '!Array'

    def __init__(self):
        super(Array, self).__init__()
        self._index = 0
        self._size = 0

    @Type.value.setter
    def value(self, v):
        self._value = v
        self._size = len(v)
        self._index = len(v)

    def unpack(self, data):
        self._addr = data.tell()
        self._vanilla = data.vanilla
        key = data.read_uint8()
        if 0x90 <= key < 0xA0:
            self._size = key & 0x0F
        elif key == 0xDC:
            self._size = data.read_uint16()
        else:
            sys.exit('Array not setup for key', hex(key))
        self._value = [None] * self._size
        return self._size

    def append(self, v):
        assert self._index < self._size
        self._value[self._index] = v
        self._index += 1

    def build(self):
        self._size = len(self.value)
        assert self._size <= 0xFFFF
        data = bytearray()
        if self._size <= 0x0F:
            key = 0x90 + self._size
            data += Byte.get_uint8(key)
        elif self._size <= 0xFFFF:
            data += Byte.get_uint8(0xDC)
            data += Byte.get_uint16(self._size)
        else:
            sys.exit('Build array not setup for size', hex(self._size))
        for element in self.value:
            data += element.build()
        return data

    def __hash__(self):
        t = (hash(elem) for elem in self._value)
        return hash(t)

    def __eq__(self, other):
        if len(self._value) != len(other._value):
            return False
        for a, b in zip(self._value, other._value):
            if a != b:
                return False
        return True


def representor_array(dumper, data):
    return dumper.represent_sequence(Array.yaml_tag, data._value)

def constructor_array(loader, data):
    sequence = loader.construct_sequence(data)
    obj = Array()
    obj.value = sequence
    return obj

yaml.add_representer(Array, representor_array)
yaml.SafeLoader.add_constructor(Array.yaml_tag, constructor_array)


# class Array16(Type):
#     yaml_tag = '!Array16'

#     def __init__(self):
#         super(Array16, self).__init__()
#         self._index = 0
#         self._size = 0

#     @Type.value.setter
#     def value(self, v):
#         self._value = v
#         self._size = len(v)
#         self._index = len(v)

#     def unpack(self, data):
#         self._addr = data.tell()
#         self._vanilla = data.vanilla
#         key = data.read_uint8()
#         assert key == 0xDC
#         self._size = data.read_uint16()
#         self._value = [None] * self._size
#         return self._size

#     def append(self, v):
#         assert self._index < self._size
#         self._value[self._index] = v
#         self._index += 1

#     def build(self):
#         assert self._size <= 0xFFFF
#         key = 0xDC
#         data = bytearray()
#         data += Byte.get_uint8(key)
#         data += Byte.get_uint16(self._size)
#         for i, element in enumerate(self.value):
#             data += element.build()
#         return data

#     def __hash__(self):
#         t = (hash(elem) for elem in self._value)
#         return hash(t)

#     def __eq__(self, other):
#         if len(self._value) != len(other._value):
#             return False
#         for a, b in zip(self._value, other._value):
#             if a != b:
#                 return False
#         return True


# def representor_array16(dumper, data):
#     return dumper.represent_sequence(Array16.yaml_tag, data._value)

# def constructor_array16(loader, data):
#     sequence = loader.construct_sequence(data)
#     obj = Array16()
#     obj.value = sequence
#     return obj

# yaml.add_representer(Array16, representor_array16)
# yaml.SafeLoader.add_constructor(Array16.yaml_tag, constructor_array16)
