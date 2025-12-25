import random
from dataclasses import dataclass, fields

from pak import Mod
from rando import Rando
from typing import Optional


@dataclass
class StatsData:
    hp: int
    sp: int
    atkp: int
    defp: int
    atkm: int
    defm: int
    agi: int
    crt: int
    hit: int
    avd: int


class Stats:
    def __init__(self, array):
        self._array = array

    def copy(self, data):
        for field in fields(StatsData):
            value = getattr(data, field.name)
            setattr(self, field.name, value)

    @property
    def hp(self):
        return self._array[1]

    @hp.setter
    def hp(self, value):
        self._array[1] = value

    @property
    def sp(self):
        return self._array[2]

    @sp.setter
    def sp(self, value):
        self._array[2] = value

    @property
    def atkp(self):
        return self._array[9]

    @atkp.setter
    def atkp(self, value):
        self._array[9] = value

    @property
    def defp(self):
        return self._array[10]


    @defp.setter
    def defp(self, value):
        self._array[10] = value

    @property
    def atkm(self):
        return self._array[11]

    @atkm.setter
    def atkm(self, value):
        self._array[11] = value

    @property
    def defm(self):
        return self._array[12]

    @defm.setter
    def defm(self, value):
        self._array[12] = value

    @property
    def agi(self):
        return self._array[13]

    @agi.setter
    def agi(self, value):
        self._array[13] = value

    @property
    def crt(self):
        return self._array[14]

    @crt.setter
    def crt(self, value):
        self._array[14] = value

    @property
    def hit(self):
        return self._array[15]

    @hit.setter
    def hit(self, value):
        self._array[15] = value

    @property
    def avd(self):
        return self._array[16]

    @avd.setter
    def avd(self, value):
        self._array[16] = value


class StatsRange:
    def __init__(self, idx):
        self._pc = Mod.load_table('Character/CharaPlayer').get_row(idx)
        self.base_values = Stats(self._pc.m_Param)
        self.max_values = Stats(self._pc.m_MaxParam)


class StatsDataRange:
    def __init__(self, stats):
        self.base_values = StatsData(stats.base_values.hp, stats.base_values.sp,
                                      stats.base_values.atkp, stats.base_values.defp,
                                      stats.base_values.atkm, stats.base_values.defm,
                                      stats.base_values.agi, stats.base_values.crt,
                                      stats.base_values.hit, stats.base_values.avd)
        self.max_values = StatsData(stats.max_values.hp, stats.max_values.sp,
                                     stats.max_values.atkp, stats.max_values.defp,
                                     stats.max_values.atkm, stats.max_values.defm,
                                     stats.max_values.agi, stats.max_values.crt,
                                     stats.max_values.hit, stats.max_values.avd)


class PcStats(Rando):
    def __init__(self, settings):
        self._shuffle = settings['pc_stats'] == 'Shuffle'
        self._random = settings['pc_stats'] == 'Random'

    def run(self):
        if not (self._shuffle or self._random):
            return

        players = load_player_stats()
        mc_prologue = players['MC_Prologue']
        del players['MC_Prologue']

        if self._shuffle:
            shuffle_player_stats(players)
        else:
            assert self._random
            random_player_stats(players)

        # Make prologue stats the same as MC warrior
        mc_prologue.base_values.copy(players['MC_Warrior'].base_values)
        mc_prologue.max_values.copy(players['MC_Warrior'].max_values)


def shuffle_player_stats(players):
    vanilla = []
    for stats in players.values():
        vanilla.append(StatsDataRange(stats))

    random.shuffle(vanilla)
    for slot, candidate in zip(players.values(), vanilla):
        slot.base_values.copy(candidate.base_values)
        slot.max_values.copy(candidate.max_values)

    # random.shuffle(vanilla)
    # for slot, candidate in zip(players.values(), vanilla):
    #     slot.max_values.copy(candidate.max_values)


# Consider nonuniform distributions
# Is it worth using the same interp param for base and max values?
def random_player_stats(players):
    basevalues = [pc.base_values for pc in players.values()]
    maxvalues = [pc.max_values for pc in players.values()]

    def random_data(key):
        minval_max = 10000
        maxval_max = 0
        rmin = 1
        rmax = 0

        # r: interpolation values shifted and stretched
        # to ensure a wide spread in the stats
        # stats can still be very biased (imo interesting)
        r = [random.random() for _ in range(len(players))]
        for ri in r:
            rmin = min(rmin, ri)
            rmax = max(rmax, ri)
        dr = rmax - rmin
        for i, ri in enumerate(r):
            r[i] = (ri - rmin) * dr

        def run(data):
            minval = 10000
            maxval = 0
            for pc in data:
                minval = min(minval, getattr(pc, key))
                maxval = max(maxval, getattr(pc, key))

            for i, (ri, pc) in enumerate(zip(r, data)):
                value = minval + (maxval - minval) * ri
                setattr(pc, key, int(value))

        run(basevalues)
        run(maxvalues)

    for field in fields(StatsData):
        random_data(field.name)


def load_player_stats():
    return {
        'MC_Warrior': StatsRange(901),
        'MC_Apothecary': StatsRange(902),
        'MC_Thief': StatsRange(903),
        'MC_Scholar': StatsRange(904),
        'MC_Cleric': StatsRange(905),
        'MC_Hunter': StatsRange(906),
        'MC_Merchant': StatsRange(907),
        'MC_Dancer': StatsRange(908),
        'MC_Prologue': StatsRange(909),
        'Viator': StatsRange(10101),
        'Reime': StatsRange(10201),
        'Ludo': StatsRange(10302),
        'Carinda': StatsRange(10402),
        'Celsus': StatsRange(10503),
        'Heidne': StatsRange(10603),
        'Esperre': StatsRange(10704),
        'Macy': StatsRange(10804),
        'Phenn': StatsRange(10905),
        'Delitia': StatsRange(11005),
        'Pius': StatsRange(11106),
        'Laurana': StatsRange(11206),
        'Xerc': StatsRange(11307),
        'Alexia': StatsRange(11407),
        'Goodwin': StatsRange(11508),
        'Saoirse': StatsRange(11608),
        'Olberic': StatsRange(20101),
        'Tressa': StatsRange(20202),
        'Therion': StatsRange(20303),
        'Alfyn': StatsRange(20404),
        "H'aanit": StatsRange(20505),
        'Ophilia': StatsRange(20606),
        'Cyrus': StatsRange(20707),
        'Primrose': StatsRange(20808),
        'Bargello': StatsRange(30103),
        'Alaune': StatsRange(30207),
        'Richard': StatsRange(30301),
        'Solon': StatsRange(30407),
        'Eltrix': StatsRange(30501),
        'Rondo': StatsRange(30701),
        'Tatloch': StatsRange(30808),
        'Stia': StatsRange(40204),
        'Sazantos': StatsRange(50101),
        'El': StatsRange(50201),
        'Isla': StatsRange(60107),
    }
