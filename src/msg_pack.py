import yaml

from msg_types import *
from table import Table
from utility import File, Byte


class MsgPack:
    def __init__(self, data, size):
        self._parsed = []
        assert size > 0, "NOT MSGPACK FORMATTING"
        self._target = data.tell() + size
        self._parse(data)
        assert data.read_uint32() == 0
        self.set_table(self._parsed)

    def set_table(self, data):
        self._parsed = data
        self.table = Table(data)

    def dump(self, filename):
        self.table.update()
        with open(filename, 'w') as file:
           yaml.dump(self._parsed, file, default_flow_style=False)

    def _parse(self, data, store=True):
        if data.tell() == self._target:
            return
        key = data.peek()
        match key:
            case _ if key < 0x80:
                m = Int()
                m.unpack(data)
            case _ if 0x80 <= key < 0x90:
                m = Map()
                count = m.unpack(data)
                for _ in range(count):
                    k = self._parse(data, store=False)
                    v = self._parse(data, store=False)
                    m.append(k, v)
            case _ if 0x90 <= key < 0xA0:
                m = Array()
                count = m.unpack(data)
                for _ in range(count):
                    v = self._parse(data, store=False)
                    m.append(v)
            case _ if 0xa0 <= key < 0xc0:
                m = Raw()
                m.unpack(data)
            case 0xD1:
                m = Int()
                m.unpack(data)
            case 0xD2:
                m = Int()
                m.unpack(data)
            case 0xDA:
                m = Raw()
                m.unpack(data)
            case 0xDC:
                m = Array()
                count = m.unpack(data)
                for _ in range(count):
                    v = self._parse(data, store=False)
                    m.append(v)

            #### NEW IN ENEMYID
            case 0xDE:
                m = Map()
                count = m.unpack(data)
                for _ in range(count):
                    k = self._parse(data, store=False)
                    v = self._parse(data, store=False)
                    m.append(k, v)
            case 0xC2: # False
                m = Bool()
                m.unpack(data)
            case 0xC3: # True
                m = Bool()
                m.unpack(data)
            case 0xCA:
                m = Float()
                m.unpack(data)
            case 0xCC:
                m = UInt()
                m.unpack(data)
            case 0xCD:
                m = UInt()
                m.unpack(data)
            case 0xD9:
                m = Char()
                m.unpack(data)
            case 0xC0:
                m = Nil()
                m.unpack(data)
            case _ if 0xE0 <= key <= 0xFF:
                m = Int()
                m.unpack(data)
            case _:
                print("MISSING KEY", hex(key))
                print("ADDR", hex(data.tell()))
                sys.exit()

        if store:
            self._parsed.append(m)

        return m

    def build(self):
        self.table.update()
        data = bytearray()
        assert isinstance(self._parsed, list)
        for x in self._parsed:
            data += x.build()
        return data
