import os
import struct
import sys
import yaml

from dataclasses import dataclass
from functools import partial
from msg_pack import MsgPack
from utility import Byte, File


MAGIC = 0xc1832a9e


@dataclass
class Index(Byte):
    idx: int
    string: str
    id: bytearray

    def build(self):
        b = Byte.get_string(self.string)
        b += self.id
        return b

    def get(self):
        return {
            'string': self.string,
            'id': self.id.hex(),
        }

    def __repr__(self):
        i = str(self.idx).rjust(5, ' ')
        h = struct.unpack('<H', struct.pack('>H', self.idx))[0]
        h = format(h, f'04x')
        id_val = int.from_bytes(self.id, byteorder='little')
        id_val = format(id_val, f'08x')
        return f"{i} 0x{h} 0x{id_val} {self.string}"


class Indexing:
    index_id = dict()

    def __init__(self, count, data):
        self.index = dict()
        self.index_name = dict()
        for i in range(count):
            string = data.read_string()
            key = data.read_bytes(4)
            idx = Index(i, string, key)
            self.index[i] = idx
            self.index_name[idx.string] = i
            if idx.string in Indexing.index_id:
                assert Indexing.index_id[idx.string] == idx.id
            else:
                Indexing.index_id[idx.string] = idx.id

    def build(self):
        data = bytearray()
        for index in self.index.values():
            data += index.build()
        return data

    def get_name(self, value):
        name = self.index[value & 0xffffffff].string
        value >>= 32
        if value:
            return f"{name}_{value-1}"
        return name

    def get_index(self, name):
        if name in self.index_name:
            idx1 = self.index_name[name]
        else:
            idx1 = -1

        if name.isdigit():
            return idx1

        n = name.split('_')
        v = n.pop()
        if v.isnumeric() and (v[0] != '0' or len(v) == 1):
            idx2 = int(v) + 1 << 32
            b = '_'.join(n)
            if b in self.index_name:
                idx2 += self.index_name[b]
            else:
                idx2 = -1
        else:
            idx2 = -1

        idx = max(idx1, idx2)
        if idx >= 0:
            return idx

        # assert name in UAsset.index_id, f'Missing {name}'
        self.add_index(name)
        return Byte.get_index(name)

    def add_index(self, name):
        # If already in the object's index_name, do nothing
        if name in self.index_name:
            assert name in Indexing.index_id
            return
        # Test the full name first
        if name not in Indexing.index_id:
            # Test the basename
            n = name.split('_')
            v = n.pop()
            basename = '_'.join(n)
            assert v.isnumeric()
            assert v[0] != '0', name
            if basename not in Indexing.index_id:
                sys.exit(f"{name} is not in Indexing.index_id yet!")
            # Use the basename instead of the full name
            name = basename
        # Add new index to uasset
        i = len(self.index)
        self.index[i] = Index(i, name, Indexing.index_id[name])
        self.index_name[name] = i

    def add_new_index(self, name, hash_value):
        assert name not in self.index_name
        i = len(self.index)
        hash_bytes = int.to_bytes(hash_value, length=4, byteorder='little')
        self.index[i] = Index(i, name, hash_bytes)
        self.index_name[name] = i
        Indexing.index_id[name] = hash_bytes


class ChunkExports(Byte):
    def __init__(self, data, indexing, uasset_size):
        self.data = data
        self.indexing = indexing
        self.p1 = data.read_int32_le() # class (e.g. DataTableStruct, BlueprintGeneratedClass)
        self.p2 = data.read_int32_le() # CoreUObject used for Blueprint, iff BlueprintGeneratedClass
        self.p3 = data.read_int32_le() # Default class
        self.p4 = data.read_int32_le()
        try:
            self.p4 = self.indexing.get_name(self.p4) # Name or number????
        except:
            pass
        self.p5 = self.indexing.get_name(data.read_uint64_le()) # Name seems to be important here
        self.p6 = data.read_uint32_le()
        self.size = data.read_int64_le()
        self.offset = data.read_uint64_le() - uasset_size
        assert data.read_uint64_le() == 0
        assert data.read_uint64_le() == 0
        assert data.read_uint32_le() == 0
        self.a1 = data.read_uint32_le() # ?
        self.a2 = data.read_uint32_le() # ?
        self.a3 = data.read_uint32_le() # Starting index for preload_dependency
        self.a4 = data.read_uint32_le() # sum(a4, a5, a6, a7) == number of preload_dependency used in this uexp chunk
        self.a5 = data.read_uint32_le()
        self.a6 = data.read_uint32_le()
        self.a7 = data.read_uint32_le()
        self.a8 = data.read_uint32_le()
        assert self.a8 == 0

        self.uexp1 = None
        self.uexp2 = None # e.g. DataTableStruct stuff

    def build(self, uasset_size, end_pointer):
        exp = bytearray()
        exp += Byte.get_int32_le(self.p1)
        exp += Byte.get_int32_le(self.p2)
        exp += Byte.get_int32_le(self.p3)
        try:
            exp += Byte.get_int32_le(self.indexing.get_index(self.p4))
        except:
            exp += Byte.get_int32_le(self.p4)
        exp += Byte.get_int64_le(self.indexing.get_index(self.p5))
        exp += Byte.get_int32_le(self.p6)
        exp += Byte.get_int64_le(end_pointer)
        exp += Byte.get_int64_le(self.offset + uasset_size)
        exp += Byte.get_int64_le(0)
        exp += Byte.get_int64_le(0)
        exp += Byte.get_int32_le(0)
        exp += Byte.get_uint32_le(self.a1)
        exp += Byte.get_uint32_le(self.a2)
        exp += Byte.get_uint32_le(self.a3)
        exp += Byte.get_uint32_le(self.a4)
        exp += Byte.get_uint32_le(self.a5)
        exp += Byte.get_uint32_le(self.a6)
        exp += Byte.get_uint32_le(self.a7)
        exp += Byte.get_uint32_le(self.a8)
        return exp

    def build_uexp(self):
        uexp = bytearray()
        if self.uexp1 is not None:
            for key, value in self.uexp1.items():
                k = key.split('__')[0]
                uexp += Byte.get_uint64_le(self.uasset.get_index(k))
                uexp += Byte.get_uint64_le(self.uasset.get_index(value.data_type))
                uexp += value.build(self.uasset)
        uexp += Byte.get_uint64_le(self.uasset.get_index('None'))

        if self.uexp2 is not None:
            try:
                uexp += self.uexp2.build()
            except:
                assert type(self.uexp2) == bytearray or type(self.uexp2) == bytes
                uexp += self.uexp2

        return uexp


class Export:
    def __init__(self, export):
        assert export.read_uint32() == 0
        assert export.read_uint16() == 3
        size = export.read_int32_le()
        if size > 0:
            self.data = MsgPack(export, size)
            assert export.read_uint32() == 0
        else:
            raise NotImplementedError("Not setup for UExport")

    def build(self):
        data = self.data.build()
        exp = bytearray()
        exp += Byte.get_uint32(0)
        exp += Byte.get_uint16(3)
        if isinstance(self.data, MsgPack):
            exp += Byte.get_uint32_le(len(data))
            exp += data
            exp += Byte.get_uint32(0)
        else:
            exp += Byte.get_uint32_le(self.tbd)
            exp += data
        return exp


class ChunkImports(File):
    def __init__(self, data, indexing):
        self.indexing = indexing
        self.p1 = indexing.get_name(data.read_uint64_le())
        self.p2 = indexing.get_name(data.read_uint64_le())
        self.p3 = data.read_int32_le()
        self.p4 = indexing.get_name(data.read_uint64_le())
        self.p5 = data.read_int32_le()
        assert self.p5 == 0

    def build(self):
        imp = bytearray()
        imp += Byte.get_uint64_le(self.indexing.get_index(self.p1))
        imp += Byte.get_uint64_le(self.indexing.get_index(self.p2))
        imp += Byte.get_int32_le(self.p3)
        imp += Byte.get_uint64_le(self.indexing.get_index(self.p4))
        imp += Byte.get_int32_le(self.p5)
        return imp

    def __repr__(self):
        return f"  {self.p1}\n  {self.p2}\n  {self.p3}\n  {self.p4}\n  {self.p5}"


class Imports:
    def __init__(self, count, data, indexing):
        self.imports = dict()
        for i in range(count):
            self.imports[i+1] = ChunkImports(data, indexing)

    def build(self):
        data = bytearray()
        for imp in self.imports.values():
            data += imp.build()
        return data


class Depends:
    def __init__(self, count, data):
        self.depends = dict()
        for i in range(count):
            self.depends[i+1] = data.read_int32_le()
            assert self.depends[i+1] == 0

    def build(self):
        data = bytearray()
        for depend in self.depends.values():
            data += Byte.get_int32_le(depend)
        return data


class PreloadDependency:
    def __init__(self, count, data):
        self.preload = dict()
        for i in range(count):
            self.preload[i+1] = data.read_int32_le()

    def build(self):
        data = bytearray()
        for preload in self.preload.values():
            data += Byte.get_int32_le(preload)
        return data


class DataAsset:
    def __init__(self, basename):
        print(f'Loading data from {basename}')
        f_uasset = basename.with_suffix('.uasset')
        f_uexp = basename.with_suffix('.uexp')
        if not f_uasset.exists():
            raise FileNotFoundError('File {f_uasset} does not exist')
        if not f_uexp.exists():
            raise FileNotFoundError('File {f_uexp} does not exist')
        with open(f_uasset, 'rb') as file:
            uasset = bytearray(file.read())
        with open(f_uexp, 'rb') as file:
            uexp = bytearray(file.read())
        self.initialize(basename, uasset, uexp)

    def get_table(self, idx=None):
        if idx is None:
            if len(self.uexp_data) == 1:
                idx = 0
            else:
                raise ValueError(f'get_table: Must specify index for {self.basename}')
        if isinstance(self.uexp_data[idx].data, MsgPack):
            return self.uexp_data[idx].data.table
        print('Not MsgPack format, no table to return', self.basename)
        sys.exit()

    def dump_uexp(self, index=None):
        def dump(idx):
            if isinstance(self.uexp_data[idx].data, MsgPack):
                basename = os.path.basename(self.basename)
                dirname = os.path.dirname(self.basename)
                if not os.path.exists(dirname):
                    os.makedirs(dirname)
                if idx > 0:
                    outfile = f'{dirname}/{basename}_EXPORT_{idx}.yaml'
                else:
                    outfile = f'{dirname}/{basename}.yaml'
                self.uexp_data[idx].data.dump(outfile)
                print('Dumped', outfile)
            else:
                print('Not MsgPack format, cannot dump', self.basename)

        if index is not None:
            print('Dumping export', index)
            dump(index)
        else:
            for idx in range(self.n_exports):
                dump(idx)

    def load_yaml(self, filename):
        idx = 0
        if '_EXPORT_' in filename:
            idx = int(filename.split('_')[-1].split('.')[0])

        assert isinstance(self.uexp_data[idx].data, MsgPack), "load_yaml: Not MsgPack format file " + self.basename
        with open(filename, 'r') as file:
            data = yaml.safe_load(file)

        self.uexp_data[idx].data.set_table(data)

    def initialize(self, basename, uasset, uexp):
        self.basename = basename

        self.uasset = File(uasset)
        self.uexp = File(uexp)

        self._initialize_uasset()
        self._initialize_uexp()

        # Store checksum of files
        # uexp can be different when repacked, even if unmodified
        # uasset should only get modded if uexp changes size AND uexp is modded
        # hence use vanilla uasset for checksum
        _, ue = self.build()
        self.uasset.set_data(uasset)
        self.uexp.set_data(ue)

    def _initialize_uasset(self):
        ### READ HEADER ###
        assert self.uasset.read_uint32() == MAGIC
        assert self.uasset.read_uint32_le() == 0xfffffff8
        assert self.uasset.read_uint64_le() == 0
        assert self.uasset.read_uint64_le() == 0
        assert self.uasset.read_uint32_le() == 0
        # Size of uasset/umap file
        self.uasset_size = self.uasset.read_uint32_le()
        assert self.uasset_size == self.uasset.size
        self.filepath = self.uasset.read_string()
        # Encoding???
        self.encoding = self.uasset.read_uint32_le()
        assert self.encoding in [0x80002200]

        self.n_indexing = self.uasset.read_uint32_le()
        self.o_indexing = self.uasset.read_uint64_le()
        self.o_indexing_end = self.uasset.read_uint64_le() ### TBD
        assert self.uasset.read_uint32_le() == 0

        # Counts and offsets
        self.n_exports = self.uasset.read_uint32_le()
        self.o_exports = self.uasset.read_uint32_le()
        self.n_imports = self.uasset.read_uint32_le()
        self.o_imports = self.uasset.read_uint32_le()
        self.o_depends = self.uasset.read_uint32_le()
        self.n_depends = self.n_exports
        assert self.uasset.read_uint64_le() == 0
        assert self.uasset.read_uint64_le() == 0
        if self.n_exports != 1:
            print("TODO: CHECK", self.basename, "has", self.n_exports, "exports")
        # assert self.n_exports == 1

        # ID for the file
        self.guid = self.uasset.read_bytes(0x10)

        # TBD (GenerationCount?)
        assert self.uasset.read_uint32_le() == 1

        # Repeats of stuff
        assert self.uasset.read_uint32_le() == self.n_exports
        assert self.uasset.read_uint32_le() == self.n_indexing

        assert self.uasset.read_uint64_le() == 0
        assert self.uasset.read_uint64_le() == 0
        assert self.uasset.read_uint64_le() == 0
        assert self.uasset.read_uint64_le() == 0
        assert self.uasset.read_uint32_le() == 0

        # More TBD stuff (u = unknown)
        self.u_tbd_4 = self.uasset.read_uint32_le()
        assert self.uasset.read_uint32_le() == 0

        # More counts and offsets
        self.o_asset_reg_data = self.uasset.read_uint32_le()
        self.o_bulk_data_start = self.uasset.read_uint64_le()
        assert self.o_bulk_data_start == self.uasset.size + self.uexp.size - 4
        assert self.uasset.read_uint64_le() == 0
        self.n_preload_dependency = self.uasset.read_uint32_le()
        self.o_preload_dependency = self.uasset.read_uint32_le()
        assert self.o_preload_dependency - self.o_asset_reg_data == 4
        # assert self.uasset.read_uint32_le() == 0
        self.u_tbd_5 = self.uasset.read_uint32_le() ## NB: close to n_index
        assert self.uasset.read_int32_le() == -1
        assert self.uasset.read_int32_le() == -1
        assert self.uasset.read_int32_le() == -1

        assert self.uasset.tell() == self.o_indexing
        self.indexing = Indexing(self.n_indexing, self.uasset)

        assert self.uasset.tell() == self.o_imports
        self.imports = Imports(self.n_imports, self.uasset, self.indexing)

        assert self.uasset.tell() == self.o_exports
        self.exports = [ChunkExports(self.uasset, self.indexing, self.uasset_size) for _ in range(self.n_exports)]

        assert self.uasset.tell() == self.o_depends
        self.depends = Depends(self.n_depends, self.uasset)

        assert self.uasset.tell() == self.o_asset_reg_data
        self.asset_reg_data = self.uasset.read_uint32_le()
        assert self.asset_reg_data == 0

        self.preload_dependency = PreloadDependency(self.n_preload_dependency, self.uasset)

        assert self.uasset.tell() == self.uasset.size

    def _initialize_uexp(self):
        self.uexp_size = self.uexp.size
        self.uexp_data = []
        self.uexp.seek(0)
        for i in range(self.n_exports):
            exp = File(self.uexp.read_bytes(self.exports[i].size))
            export = Export(exp)
            self.uexp_data.append(export)
        assert self.uexp.read_uint32() == MAGIC
        assert self.uexp.tell() == self.uexp.size

    def build(self):
        data = bytearray()
        def update_offset(addr):
            assert addr > 0
            data[addr:addr+4] = Byte.get_uint32_le(len(data))

        uexp_sizes = []
        uexp = bytearray()
        for exp in self.uexp_data:
            b = exp.build()
            uexp_sizes.append(len(b))
            uexp += b
        uexp += Byte.get_uint32(MAGIC)
        uexp_size = len(uexp)

        # Next must calculate size of uasset (assumes nothing else will change in size!)
        indexing = self.indexing.build()
        imports = self.imports.build()
        depends = self.depends.build()
        preload_dependency = self.preload_dependency.build()
        exports_TEMPORARY = [export.build(0, 0) for export in self.exports]
        exports_SIZE = sum([len(e) for e in exports_TEMPORARY])
        uasset_size = self.o_indexing + len(indexing) + len(imports) \
            + exports_SIZE + len(depends) + 4 + len(preload_dependency)
        exports = [exp.build(uasset_size, pointer) for exp, pointer in zip(self.exports, uexp_sizes)]

        data += Byte.get_uint32_le(0x9e2a83c1)
        data += Byte.get_uint32_le(0xfffffff8)
        data += Byte.get_uint64_le(0)
        data += Byte.get_uint64_le(0)
        data += Byte.get_uint32_le(0)
        offset_uasset_size = len(data)
        data += Byte.get_uint32_le(0)
        data += Byte.get_string(self.filepath)
        data += Byte.get_uint32_le(self.encoding)

        data += Byte.get_uint32_le(self.n_indexing)
        offset_o_indexing = len(data)
        data += Byte.get_uint64_le(self.o_indexing)
        offset_o_indexing_end = len(data)
        data += Byte.get_uint64_le(self.o_indexing_end)
        data += Byte.get_uint32_le(0)

        data += Byte.get_uint32_le(self.n_exports)
        offset_o_exports = len(data)
        data += Byte.get_uint32_le(self.o_exports)
        data += Byte.get_uint32_le(self.n_imports)
        offset_o_imports = len(data)
        data += Byte.get_uint32_le(self.o_imports)
        offset_o_depends = len(data)
        data += Byte.get_uint32_le(self.o_depends)
        data += Byte.get_uint64_le(0)
        data += Byte.get_uint64_le(0)

        data += self.guid

        data += Byte.get_uint32_le(1)

        data += Byte.get_uint32_le(self.n_exports)
        data += Byte.get_uint32_le(self.n_indexing)

        data += Byte.get_uint64_le(0)
        data += Byte.get_uint64_le(0)
        data += Byte.get_uint64_le(0)
        data += Byte.get_uint64_le(0)
        data += Byte.get_uint32_le(0)

        data += Byte.get_uint32_le(self.u_tbd_4)
        data += Byte.get_uint32_le(0)

        offset_o_asset = len(data)
        data += Byte.get_uint32_le(self.o_asset_reg_data)
        data += Byte.get_uint64_le(uasset_size + uexp_size - 4)
        data += Byte.get_uint64_le(0)

        data += Byte.get_uint32_le(self.n_preload_dependency)
        offset_o_preload = len(data)
        data += Byte.get_uint32_le(self.o_preload_dependency)
        data += Byte.get_uint32_le(self.u_tbd_5)
        data += Byte.get_int32_le(-1)
        data += Byte.get_int32_le(-1)
        data += Byte.get_int32_le(-1)

        update_offset(offset_o_indexing)
        data += indexing
        update_offset(offset_o_indexing_end)

        update_offset(offset_o_imports)
        data += imports

        update_offset(offset_o_exports)
        for export in exports:
            data += export

        update_offset(offset_o_depends)
        data += depends

        update_offset(offset_o_asset)
        data += Byte.get_uint32_le(0)

        update_offset(offset_o_preload)
        data += preload_dependency

        assert len(data) == uasset_size
        update_offset(offset_uasset_size)

        uasset = data[:uasset_size]
        return uasset, uexp
