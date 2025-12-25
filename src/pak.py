import crcmod
import hashlib
import os
import zlib

from assets import DataAsset
from pathlib import Path, PurePosixPath
from utility import Byte, File


MAGIC = 0x0b5a6f12e1


class Entry:

    def __init__(self):
        self._is_modded = False
        self._data = None
        self._sha = None
        self._extracted = False
        self._sha_decomp = None

        self.flags = None                     #pak.read_uint32()
        self.is_offset_32bit_safe = None      #self.flags & (1 << 31) > 0
        self.is_uncomp_size_32bit_safe = None #self.flags & (1 << 30) > 0
        self.is_size_32bit_safe = None        #self.flags & (1 << 29) > 0
        self.comp_method_idx = 0              #(self.flags >> 23) & 0x3F
        self.is_encrypted = 0                 #self.flags & (1 << 22) > 0
        assert not self.is_encrypted
        self.comp_blk_cnt = None              #(self.flags >> 6) & 0xFFFF
        self.calc_max_comp_blk_size = None    #(self.flags & 0x3F) < 0x3F

        self.max_comp_blk_size = None
        self.offset = None
        self.uncomp_size = None
        self.comp_size = None
        self.return_size = None
        # assert self.return_size <= self.comp_size
        self.comp_blk_sizes = None
        self.max_comp_blk_size = None

    @property
    def data(self):
        return self._data

    @data.setter
    def data(self, new_data):
        self._data = new_data

    @data.deleter
    def data(self):
        self._data = None
        self._sha_decomp = None
        self._is_modded = False
        self._extracted = False

    @property
    def is_modded(self):
        return self._is_modded

    @property
    def extracted(self):
        return self._extracted

    def build_entry(self):
        base = 0
        size = 0x10000
        data = bytearray([])
        self.comp_blk_sizes = []
        assert not self.is_encrypted

        if len(self._data) >= 256:
            self.comp_method_idx = 1
            while base < len(self._data):
                start = len(data)
                tmp = zlib.compress(self._data[base:base+size])
                data += tmp
                end = len(data)
                self.comp_blk_sizes.append(end - start)
                base += size
            self.comp_blk_cnt = len(self.comp_blk_sizes)
            self.comp_size = len(data)
            self.uncomp_size = len(self._data)
            self.return_size = self.comp_size
            assert not self.is_encrypted
            self._sha = hashlib.sha1(data[:self.comp_size]).digest()
        else:
            self.uncomp_size = len(self._data)
            self.comp_size = self.uncomp_size
            self.return_size = self.uncomp_size
            assert not self.is_encrypted
            data = self._data
            self._sha = hashlib.sha1(data).digest()

        if self.comp_method_idx > 0:
            self.max_comp_blk_size = min(0x10000, self.uncomp_size)
            self.calc_max_comp_blk_size = (self.max_comp_blk_size >> 11) << 11 == self.max_comp_blk_size
            # assert self.comp_blk_cnt > 0
        else:
            self.calc_max_comp_blk_size = False
            self.comp_blk_cnt = 0
            assert len(self.comp_blk_sizes) == 0

        entry = bytearray([0]*8)
        entry += Byte.get_uint64_le(self.comp_size)
        entry += Byte.get_uint64_le(self.uncomp_size)
        entry += Byte.get_uint32_le(self.comp_method_idx)
        entry += self._sha
        if self.comp_blk_cnt > 0:
            entry += Byte.get_uint32_le(self.comp_blk_cnt)
            offset = len(entry) + 8*2*self.comp_blk_cnt + 5
            for size in self.comp_blk_sizes:
                entry += Byte.get_uint64_le(offset)
                offset += size
                entry += Byte.get_uint64_le(offset)
            entry += Byte.get_uint8_le(self.is_encrypted)
            entry += Byte.get_uint32_le(self.max_comp_blk_size)
        else:
            entry += Byte.get_uint8_le(self.is_encrypted)
            entry += Byte.get_uint32_le(0)
        entry += data
        return entry

    def build_encoding(self):
        self.is_offset_32bit_safe = self.offset < 0x7fffffff
        self.is_uncomp_size_32bit_safe = self.uncomp_size < 0x7fffffff
        self.is_size_32bit_safe = self.comp_size < 0x7fffffff

        self.flags = self.is_offset_32bit_safe << 31 \
            | self.is_uncomp_size_32bit_safe << 30 \
            | self.is_size_32bit_safe << 29 \
            | self.comp_method_idx << 23 \
            | self.is_encrypted << 22 \
            | self.comp_blk_cnt << 6

        if self.calc_max_comp_blk_size:
            self.flags |= self.max_comp_blk_size >> 11
        elif self.comp_blk_cnt > 0:
            self.flags |= 0x3f

        arr = Byte.get_uint32_le(self.flags)
        if self.comp_blk_cnt:
            if not self.calc_max_comp_blk_size:
                arr += Byte.get_uint32_le(self.max_comp_blk_size)
                assert self.max_comp_blk_size < 0x10000

        if self.is_offset_32bit_safe:
            arr += Byte.get_uint32_le(self.offset)
        else:
            arr += Byte.get_uint64_le(self.offset)

        if self.is_uncomp_size_32bit_safe:
            arr += Byte.get_uint32_le(self.uncomp_size)
        else:
            arr += Byte.get_uint64_le(self.uncomp_size)

        if self.comp_method_idx > 0:
            if self.is_size_32bit_safe:
                arr += Byte.get_uint32_le(self.comp_size)
            else:
                arr += Byte.get_uint64_le(self.comp_size)
        else:
            assert self.comp_size == self.uncomp_size

        if self.is_encrypted and self.comp_method_idx and self.comp_blk_cnt == 1:
            arr += Byte.get_uint32_le(self.return_size)

        if self.comp_blk_cnt > 1:
            for size in self.comp_blk_sizes:
                arr += Byte.get_uint32_le(size)

        return arr


class Mod(Byte):
    rootdir = None

    @classmethod
    def set_rootdir(cls, rootdir):
        cls.rootdir = Path(rootdir) / 'Content' / 'Local' / 'DataBase'

    @classmethod
    def initialize(cls):
        cls.entry_dict = {}  ## FOR MODDED ENTRY ONLY
        cls.size_entries = None
        cls.pak = None
        cls.mountpoint = None
        cls.num_modded_files = 0
        cls.pakname = None
        cls.crc32 = None
        cls.offset_encoding = None
        cls.offset_path_hash = None
        cls.start_path_hash = None
        cls.size_path_hash = None
        cls.offset_dir_idx = None
        cls.start_dir_idx = None
        cls.size_dir_idx = None
        cls.dir_contents = {'/':[]}
        cls._data = dict()

    @classmethod
    def load_table(cls, filename):
        if cls.rootdir:
            filename = cls.rootdir.joinpath(filename)
        return cls.load_file(filename).get_table()

    @classmethod
    def load_file(cls, fullname):
        fname = str(fullname)
        i = fname.index('Octopath_Traveler0')
        filename_uasset = f'../../../{fname[i:]}.uasset'.replace('\\', '/')
        filename_uexp = filename_uasset.replace('.uasset', '.uexp')
        if (filename_uasset, filename_uexp) not in cls._data:
            cls._data[(filename_uasset, filename_uexp)] = DataAsset(fullname)
        return cls._data[(filename_uasset, filename_uexp)]

    @classmethod
    def add_entry(cls, filename, data):
        entry = Entry()
        entry.data = data
        # assert entry.is_modded
        cls.entry_dict[filename] = entry
        cls.num_modded_files = len(cls.entry_dict)

    @classmethod
    def _build_entry(cls):
        assert len(cls.pak) == 0
        for entry in cls.entry_dict.values():
            entry.offset = len(cls.pak)
            cls.pak += entry.build_entry()
        cls.size_entries = len(cls.pak)

    @classmethod
    def _build_mountpoint(cls):
        if cls.num_modded_files == 0:
            return
        assert len(cls.pak) == cls.size_entries
        filenames = iter(cls.entry_dict.keys())
        path = next(filenames).split('/')[:-1]
        for filename in filenames:
            tmp = filename.split('/')[:-1]
            i = 0
            for p, t in zip(path, tmp):
                if p != t: break
                i += 1
            path = path[:i]
        cls.mountpoint = '/'.join(path) + '/'
        cls.pak += cls.get_string(cls.mountpoint)

    @classmethod
    def _build_num_modded_files(cls):
        assert len(cls.entry_dict) == cls.num_modded_files
        cls.pak += cls.get_uint32_le(cls.num_modded_files)

    @classmethod
    def calc_crc32(cls, arr):
        b_arr = bytearray([0]*len(arr)*4)
        if isinstance(arr, str):
            for i,a in enumerate(arr.lower()):
                b_arr[i*4] = ord(a)
        else:
            for i,a in enumerate(arr):
                b_arr[i*4] = a
        f = crcmod.mkCrcFun(0x104C11DB7, initCrc=0xFFFFFFFF, xorOut=0)
        return 0xFFFFFFFF - f(b_arr)

    @classmethod
    def _build_crc32(cls, pakname):
        cls.pakname = os.path.basename(pakname)
        cls.crc32 = cls.calc_crc32(cls.mountpoint + 'Paks/' + cls.pakname)
        cls.pak += cls.get_uint64_le(cls.crc32)

    @classmethod
    def _add_buffers(cls):
        cls.offset_path_hash = len(cls.pak)
        cls.pak += b'\x00' * (4 + 8*2 + 20)
        cls.offset_dir_idx = len(cls.pak)
        cls.pak += b'\x00' * (4 + 8*2 + 20)

    @classmethod
    def _build_encoding(cls):
        cls.offset_encoding = {}
        encoding = bytearray()
        for filename, entry in cls.entry_dict.items():
            cls.offset_encoding[filename] = len(encoding)
            encoding += entry.build_encoding()
        cls.pak += cls.get_uint32_le(len(encoding))
        cls.pak += encoding
        cls.pak += b'\x00'*4

    @classmethod
    def _patch_file(cls, offset, start, size):
        arr = cls.get_uint32_le(1)
        arr += cls.get_uint64_le(start)
        arr += cls.get_uint64_le(size)
        chunk = cls.pak[start:start+size]
        arr += hashlib.sha1(chunk).digest()
        cls.pak[offset:offset+len(arr)] = arr
        assert len(arr) == 4 + 8*2 + 20

    @classmethod
    def calc_hash_fnv(cls, filename):
        filename = filename.lower().encode('utf16')[2:]
        offset = 0xcbf29ce484222325
        prime = 0x00000100000001b3
        fnv = offset + cls.crc32
        for f in filename:
            fnv ^= f
            fnv *= prime
            fnv &= 0xFFFFFFFFFFFFFFFF
        return fnv

    @classmethod
    def _build_path_hash(cls, encrypt):
        cls.start_path_hash = len(cls.pak)
        cls.pak += cls.get_uint32_le(cls.num_modded_files)
        for filename, entry in cls.entry_dict.items():
            f = filename.split(cls.mountpoint)[1]
            fnv = cls.calc_hash_fnv(f)
            cls.pak += cls.get_uint64_le(fnv)
            cls.pak += cls.get_uint32_le(cls.offset_encoding[filename])
        cls.pak += b'\x00'*4

        if encrypt:
            cls._extend_pak(cls.start_path_hash)

        cls.size_path_hash = len(cls.pak) - cls.start_path_hash
        cls._patch_file(cls.offset_path_hash, cls.start_path_hash, cls.size_path_hash)

    @classmethod
    def _build_dir_idx(cls, encrypt):
        cls.start_dir_idx = len(cls.pak)

        # Organize the contents of each directory
        for filename, entry in cls.entry_dict.items():
            path = filename.split(cls.mountpoint)[1].split('/')
            basename = path.pop()
            if path == []:
                cls.dir_contents['/'].append(basename)
            else:
                p = ''
                for pi in path:
                    p += pi + '/'
                    if p not in cls.dir_contents:
                        cls.dir_contents[p] = []
                cls.dir_contents[p].append(basename)

        # Build the directory data
        cls.pak += cls.get_uint32_le(len(cls.dir_contents))
        for directory in sorted(cls.dir_contents.keys()):
            file_list = cls.dir_contents[directory]
            cls.pak += cls.get_string(directory)
            cls.pak += cls.get_uint32_le(len(file_list))
            directory = cls.mountpoint + directory
            if directory[-2:] == '//':
                directory = directory[:-1]
            for basename in sorted(file_list):
                filename = directory + basename
                assert filename in cls.offset_encoding
                cls.pak += cls.get_string(basename)
                cls.pak += cls.get_uint32_le(cls.offset_encoding[filename])

        if encrypt:
            cls._extend_pak(cls.start_dir_idx)

        cls.size_dir_idx = len(cls.pak) - cls.start_dir_idx
        cls._patch_file(cls.offset_dir_idx, cls.start_dir_idx, cls.size_dir_idx)

    @classmethod
    def _build_footer(cls, encrypt):
        cls.pak += b'\x00'*16
        if encrypt:
            cls.pak += b'\x01'
        else:
            cls.pak += b'\x00'
        cls.pak += cls.get_uint64_le(MAGIC)
        cls.pak += cls.get_uint64_le(cls.size_entries)
        cls.pak += cls.get_uint64_le(cls.start_path_hash - cls.size_entries)
        cls.pak += cls._index_sha_decrypted
        comp_types = bytearray([0]*0xa0)
        comp_types[:4] = b'Zlib'
        cls.pak += comp_types

    @classmethod
    def _extend_pak(cls, addr):
        size = len(cls.pak[addr:])
        incr = (16 - (size%16)) % 16
        cls.pak += cls.pak[addr:addr+incr]
        assert len(cls.pak[addr:])%16 == 0

    @classmethod
    def _build_indexing(cls, pakname, encrypt_indexing):
        addr = len(cls.pak)
        cls._build_mountpoint()
        cls._build_num_modded_files()
        cls._build_crc32(pakname)
        cls._add_buffers()
        cls._build_encoding()
        if encrypt_indexing:
            cls._extend_pak(addr)
        cls._build_path_hash(encrypt_indexing)
        cls._build_dir_idx(encrypt_indexing)
        cls._index_sha_decrypted = hashlib.sha1(cls.pak[cls.size_entries:cls.start_path_hash]).digest()
        if encrypt_indexing:
            assert len(cls.pak[addr:])%16 == 0
            index = encrypt(cls.pak[addr:])
            assert len(index)%16 == 0
            cls.pak = cls.pak[:addr] + index

    @classmethod
    def build_pak(cls, pakname):
        cls.pak = bytearray()

        filenames = list(cls._data.keys())
        filenames.sort()

        cls.num_modded_files = 0
        cls.entry_dict = dict()
        for files in filenames:
            f_uasset, f_uexp = files
            data = cls._data[files]
            uasset, uexp = data.build()
            if data.uexp.set_data(uexp):
                # if data.uasset.set_data(uasset):
                #     cls.add_entry(f_uasset, uasset)
                cls.add_entry(f_uasset, uasset)
                cls.add_entry(f_uexp, uexp)

        if cls.num_modded_files:
            print(cls.num_modded_files, 'files modded. Building pak')
            cls._build_entry()
            cls._build_indexing(pakname, False)
            cls._build_footer(False)
        return cls.pak

    @classmethod
    def dump_pak(cls, pakname):
        print('Building', pakname)
        cls.build_pak(pakname)
        print('Dumping', pakname)
        with open(pakname, 'wb') as file:
            file.write(cls.pak)
