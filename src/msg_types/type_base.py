import struct
import yaml
from utility import Byte


class Type(yaml.YAMLObject):
    yaml_loader = yaml.SafeLoader

    def __init__(self):
        self._value = None

    @property
    def value(self):
        return self._value

    def __repr__(self):
        return f'{self.__class__.__name__}({self._value})'

    def __hash__(self):
        return hash(id(self))

    def __eq__(self, other):
        return True
