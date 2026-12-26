import json
import csv
from rando import Rando
from pak import Mod
from enum import Enum
from dataclasses import dataclass
from typing import Optional
import random
from weapons import WeaponType

from utility import get_filename

from equipment import get_similar_weapon, get_similar_armor


def load_rows(filename, *rows):
    table = Mod.load_table(filename)
    return [table.get_row(r) for r in rows]

@dataclass
class JoinData:
    name: str
    join: str ### PC who joins the party
    wish: str ### "NPC" who goes to Wishvale
    npc_tutorial: int ### tutorial flag, ensures triggered by new PC's flag
    tutorial: str ### tutorial, ensures new PC's tutorial pops up
    weapon: int
    subweapon: int
    shield: int
    helm: int
    armor: int


class JoinRows:
    def __init__(self, name, player_id, tutorial=None):
        self._name = name
        self._event_join = []
        self._event_wish = []
        self._npc_tutorial = []
        self._npc_sprite = []
        self._tutorial = []
        self._filename_event_wish = {}
        self._filename_tutorial = {}
        self._tut = tutorial
        self._player_id = player_id

    @property
    def weapon(self):
        table = Mod.load_table('Character/CharaPlayer')
        player = table.get_row(self._player_id)
        return player.m_EquipDef[0]

    @weapon.setter
    def weapon(self, value):
        table = Mod.load_table('Character/CharaPlayer')
        player = table.get_row(self._player_id)

        table = Mod.load_table('Character/JobID')
        job = table.get_row(player.m_JobID)

        player.m_EquipDef[0] = get_similar_weapon(value, weapon_type_id=job.m_BaseWeapon)

    @property
    def subweapon(self):
        table = Mod.load_table('Character/CharaPlayer')
        player = table.get_row(self._player_id)
        return player.m_EquipDef[1]

    @subweapon.setter
    def subweapon(self, value):
        table = Mod.load_table('Character/CharaPlayer')
        player = table.get_row(self._player_id)

        table = Mod.load_table('Character/JobID')
        job = table.get_row(player.m_JobID)

        player.m_EquipDef[1] = get_similar_weapon(value, weapon_type_id=job.m_SubWeapon)

    @property
    def shield(self):
        table = Mod.load_table('Character/CharaPlayer')
        player = table.get_row(self._player_id)
        return player.m_EquipDef[2]

    @shield.setter
    def shield(self, value):
        table = Mod.load_table('Character/CharaPlayer')
        player = table.get_row(self._player_id)
        player.m_EquipDef[2] = get_similar_armor(value)

    @property
    def helm(self):
        table = Mod.load_table('Character/CharaPlayer')
        player = table.get_row(self._player_id)
        return player.m_EquipDef[3]

    @helm.setter
    def helm(self, value):
        table = Mod.load_table('Character/CharaPlayer')
        player = table.get_row(self._player_id)
        player.m_EquipDef[3] = get_similar_armor(value)

    @property
    def armor(self):
        table = Mod.load_table('Character/CharaPlayer')
        player = table.get_row(self._player_id)
        return player.m_EquipDef[4]

    @armor.setter
    def armor(self, value):
        table = Mod.load_table('Character/CharaPlayer')
        player = table.get_row(self._player_id)
        player.m_EquipDef[4] = get_similar_armor(value)

    @property
    def chara_id(self):
        raise NotImplementedError
        # table = Mod.load_table('Character/CharaNpcList')
        # row = table.get_row(self.npc_sprite)
        # return row.m_CharaID

    def add_event_join(self, filename, *idx):
        rows = load_rows(filename, *idx)
        for row in rows:
            assert row.m_Command == 10029
        self._event_join += rows
        return self

    def add_event_wish(self, filename, *idx):
        assert filename not in self._filename_event_wish
        self._filename_event_wish[filename] = idx
        rows = load_rows(filename, *idx)
        for row in rows:
            assert row.m_Command == 5515
        self._event_wish += rows
        return self

    def delete_event_wish(self):
        for filename, idx in self._filename_event_wish.items():
            table = Mod.load_table(filename)
            for i in idx:
                table.del_row(i)

    def add_npc_tutorial(self, filename, *idx):
        rows = load_rows(filename, *idx)
        for row in rows:
            assert 'EvTutorial' in row.m_label
        self._npc_tutorial += rows
        return self

    def add_npc_sprite(self, filename, *idx):
        rows = load_rows(filename, *idx)
        ### NOT ALWAYS TRUE FOR OPHILIA
        # for row in rows:
        #     assert 'NPC_QuTr' in row.m_AppearLabel
        self._npc_sprite += rows
        return self

    def add_tutorial(self, filename, *idx):
        assert filename not in self._filename_tutorial
        self._filename_tutorial[filename] = idx
        rows = load_rows(filename, *idx)
        for row in rows:
            assert row.m_Command == 7100
        self._tutorial += rows
        return self

    def delete_tutorial_popup(self):
        for filename, idx in self._filename_tutorial.items():
            table = Mod.load_table(filename)
            for i in idx:
                row = table.get_row(i)
                assert row.m_Command == 7100
                table.del_row(i)

    @property
    def join(self):
        idx = self._event_join[0].m_OptAry[0]
        for row in self._event_join[1:]:
            assert idx == row.m_OptAry[0]
        return idx

    @join.setter
    def join(self, value):
        for row in self._event_join:
            row.m_OptAry[0] = value

    @property
    def wish(self):
        idx = self._event_wish[0].m_OptAry[0]
        for row in self._event_wish[1:]:
            assert idx == row.m_OptAry[0]
        return idx

    @wish.setter
    def wish(self, value):
        for row in self._event_wish:
            row.m_OptAry[0] = value

    @property
    def npc_tutorial(self):
        if self._tut is not None:
            return self._tut
        flag = self._npc_tutorial[0].m_TrigConditionID[0]
        for row in self._npc_tutorial[1:]:
            assert flag == row.m_TrigConditionID[0]
        return flag

    @npc_tutorial.setter
    def npc_tutorial(self, flag):
        if self._tut is None:
            for row in self._npc_tutorial:
                row.m_TrigConditionID[0] = flag

    # for Solon and Eltrix
    def set_tutorial_flag(self, flag, idx):
        assert len(self._npc_tutorial) == 1
        row = self._npc_tutorial[0]
        row.m_TrigConditionID[idx] = flag

    @property
    def npc_sprite(self):
        raise NotImplementedError
        # if self._sprite is not None:
        #     return self._sprite
        # value = self._npc_sprite[0].m_OwnerNPC
        # # for row in self._npc_sprite[1:]:
        # #     assert value == row.m_OwnerNPC
        # return value

    @npc_sprite.setter
    def npc_sprite(self, value):
        for row in self._npc_sprite:
            row.m_OwnerNPC = value

    @property
    def tutorial(self):
        value = self._tutorial[0].m_OptAry[0]
        for row in self._tutorial[1:]:
            assert value == row.m_OptAry[0]
        return value

    @tutorial.setter
    def tutorial(self, value):
        for row in self._tutorial:
            row.m_OptAry[0] = value


class Recruits(Rando):
    def __init__(self, settings):
        self._shuffle = settings['shuffle_recruits']
        self._include_el = settings['shuffle_recruits_include_el']
        self._include_sazantos = settings['shuffle_recruits_include_sazantos']
        self.replaced_by = {}

    def run(self):
        if not self._shuffle:
            return

        if self._include_sazantos:
            initialize_sazantos()

        if self._include_el:
            initialize_el()

        initialize_wishvale_recruits()
        initialize_phenn()

        data = load_data(self._include_el, self._include_sazantos)

        vanilla = {
            k: JoinData(k, d.join, d.wish, d.npc_tutorial, d.tutorial,
                        d.weapon, d.subweapon, d.shield, d.helm, d.armor)
            for k, d in data.items()
        }
        self.replaced_by, moved_to = shuffle_recruits(data, vanilla)

        finalize_duo_recruits(data, self.replaced_by, vanilla)
        finalize_wishvale_recruits(data, moved_to)

        if self._include_sazantos:
            finalize_sazantos(data, moved_to)

        if self._include_el:
            finalize_el(data, moved_to)

        finalize_sprites(data)


def shuffle_recruits(data, vanilla):
    index = {k: i for i, k in enumerate(vanilla.keys())}
    weights = {k: [1] * len(vanilla) for k in vanilla}
    vacant = [0] * len(vanilla)

    # Make sure she is in a mandatory slot, otherwise if skipped,
    # she can be recruited late game in Sazantos' utopia,
    # causing here tutorial to pop up unexpectedly.
    # TODO: consider just deleting her popup
    # Can players be trusted to get early recruits regardless? Arguably yes?
    weights['Stia'][index['Viator']] = 0
    weights['Stia'][index['Reime']] = 0
    weights['Stia'][index['Carinda']] = 0
    # weights['Stia'][index['Celsus']] = 0
    weights['Stia'][index['Heidne']] = 0
    weights['Stia'][index['Esperre']] = 0
    # weights['Stia'][index['Macy']] = 0
    weights['Stia'][index['Delitia']] = 0
    weights['Stia'][index['Pius']] = 0
    weights['Stia'][index['Xerc']] = 0
    # weights['Stia'][index['Alexia']] = 0
    weights['Stia'][index['Goodwin']] = 0
    weights['Stia'][index['Saoirse']] = 0
    weights['Stia'][index['Olberic']] = 0
    weights['Stia'][index['Tressa']] = 0
    weights['Stia'][index['Therion']] = 0
    weights['Stia'][index['Alfyn']] = 0
    weights['Stia'][index["H'aanit"]] = 0
    weights['Stia'][index['Ophilia']] = 0
    weights['Stia'][index['Cyrus']] = 0
    weights['Stia'][index['Primrose']] = 0
    weights['Stia'][index['Isla']] = 0

    # Make El a late-game recruit (after Master of All: Chapter 5 where she can get removed)
    if 'El' in vanilla:
        weights['El'][index['Stia']] = 0
        weights['El'][index['Phenn']] = 0
        weights['El'][index['Ludo']] = 0
        weights['El'][index['Laurana']] = 0
        weights['El'][index['Viator']] = 0
        weights['El'][index['Celsus']] = 0
        weights['El'][index['Macy']] = 0
        weights['El'][index['Alexia']] = 0
        weights['El'][index['Delitia']] = 0
        weights['El'][index['Saoirse']] = 0
        weights['El'][index['Tressa']] = 0
        weights['El'][index['Pius']] = 0
        weights['El'][index['Therion']] = 0
        weights['El'][index['El']] = 0
        weights['El'][index['Primrose']] = 0
        weights['El'][index['Heidne']] = 0
        weights['El'][index['Isla']] = 0
        if 'Sazantos' in vanilla:
            weights['El'][index['Sazantos']] = 0

    # Sazantos must be in the party before BOP can be finished
    if 'Sazantos' in vanilla:
        # Possible but can be hard to get
        weights['Sazantos'][index['Reime']] = 0
        weights['Sazantos'][index['Isla']] = 0

        # Impossible slots
        weights['Sazantos'][index['Richard']] = 0
        weights['Sazantos'][index['Bargello']] = 0
        weights['Sazantos'][index['Alaune']] = 0
        weights['Sazantos'][index['Tatloch']] = 0
        weights['Sazantos'][index['Rondo']] = 0
        weights['Sazantos'][index['Solon']] = 0
        weights['Sazantos'][index['Eltrix']] = 0


    slots = list(vanilla.keys())
    candidates = list(vanilla.keys())
    random.shuffle(candidates)
    candidates.sort(key=lambda x: sum(weights[x]))

    replaced_by = {}
    moved_to = {}
    for candidate in candidates:
        slot = random.sample(slots, counts=weights[candidate], k=1)[0]
        replaced_by[slot] = candidate
        moved_to[candidate] = slot
        for w in weights.values():
            w[index[slot]] = 0

    # Prefer to keep recruit shuffling independent from everything else,
    # e.g. class weapons shuffling. Hence keep the following separate from
    # recruit shuffling, as it has some random sampling when setting
    # weapons and subweapons.
    for candidate, slot in moved_to.items():
        # Fill slot with new recruitable PC
        d = data[slot]
        v = vanilla[candidate]
        d.join = v.join
        d.wish = v.wish
        d.npc_tutorial = v.npc_tutorial
        d.tutorial = v.tutorial

        # Update new PC's weapons/armor with those from the slot
        d = data[candidate]
        v = vanilla[slot]
        d.weapon = v.weapon
        d.subweapon = v.subweapon
        d.shield = v.shield
        d.helm = v.helm
        d.armor = v.armor

    def fill_in(name):
        if name not in vanilla:
            replaced_by[name] = name
            moved_to[name] = name

    fill_in('El')
    fill_in('Sazantos')

    return replaced_by, moved_to


def initialize_phenn():
    table = Mod.load_table('Event/VTown/T01_01/EvT01_01_08a')
    row = table.get_row(41)
    assert row.m_Command == 10029
    assert row.m_OptAry[0] == '18' # another "Phenn" other than "2"
    table.del_row(41)

    table = Mod.load_table('Event/VTown/T01_01/EvT01_01_08b')
    row = table.get_row(107)
    assert row.m_Command == 10030
    assert row.m_CharaDataId == 109
    table.del_row(107)

def initialize_sazantos():
    # Default flag for his tutorial is 0, making his tutorial ALWAYS
    # active when swapped with another recruit.
    # Just make it impossible to trigger.
    table = Mod.load_table('Npc/NpcSetList_FP_Forest_N0_9001_A1')
    row = table.get_row(99046)
    assert row.m_label == 'Event_EvTutorial_545'
    row.m_TrigConditionID[0] = '991693'

    # Keep first time Sazantos joins
    table = Mod.load_table('Event/VBoss/B04_00/EvB04_00_00_010csb')
    row = table.get_row(62)
    row.m_OptAry[0] = '42' # default '8'
    dup = table.duplicate(62)
    dup.m_Command = 5515
    dup.m_OptAry[0] = '950101' # Sazantos' UniqueID
    dup.m_OptAry[1] = ''
    dup.m_OptAry[2] = ''
    dup.m_OptAry[3] = ''
    dup.m_OptAry[4] = ''
    dup.m_OptAry[5] = ''
    dup.m_OptAry[6] = ''

    table.reset_ids()

    row = table.get_row(62)
    assert row.m_Command == 10029
    assert row.m_OptAry[0] == '42'

    row = table.get_row(63)
    assert row.m_Command == 5515
    assert row.m_OptAry[0] == '950101'

    # Delete other times Sazantos joins
    table = Mod.load_table('Event/VBoss/B04_09/EvB04_09_06a')
    row = table.get_row(131)
    assert row.m_Command == 10029
    assert row.m_OptAry[0] == '8'
    table.del_row(131)
    table = Mod.load_table('Event/VBoss/B07_00/EvB07_00_04d')
    row = table.get_row(122)
    assert row.m_Command == 10029
    assert row.m_OptAry[0] == '42'
    table.del_row(122)
    table = Mod.load_table('Event/VBoss/B07_02/EvB07_02_11c')
    row = table.get_row(55)
    assert row.m_Command == 10029
    assert row.m_OptAry[0] == '42'
    table.del_row(55)
    ## Get Sazantos beck just before Galdera fight
    # table = Mod.load_table('Event/VBoss/B08_08/EvB08_08_BEnd2a')
    # row = table.get_row(77)
    # assert row.m_Command == 10029
    # assert row.m_OptAry[0] == '42'
    # table.del_row(77)

    # Delete Sazantos leaving
    table = Mod.load_table('Event/VBoss/B04_01/EvB04_01_01_030cs')
    row = table.get_row(87)
    assert row.m_Command == 10030
    table.del_row(87)
    # Sazantos leaves after Berecain
    table = Mod.load_table('Event/VBoss/B07_03/EvSml_EvB07_03_10h_SazantosOut')
    row = table.get_row(2)
    assert row.m_Command == 10030
    table.del_row(2)
    # Prologue of Bestower of Fame
    table = Mod.load_table('Event/VBoss/B07_00/EvB07_00_04a')
    row = table.get_row(160)
    assert row.m_Command == 10030
    table.del_row(160)
    table = Mod.load_table('Event/VBoss/B07_02/EvSml_EvB07_02_09a_SazantosOut')
    row = table.get_row(2)
    assert row.m_Command == 10030
    table.del_row(2)

    # Keep Sazantos after re-recruiting PCs in Journey's End
    # NB: El will automatically stay!
    table = Mod.load_table('Event/VBoss/B08_07/EvB08_07_10c')
    row = table.get_row(36)
    assert row.m_Command == 10030
    table.del_row(36)

    gametext = Mod.load_table('GameText/Localize/EN-US/SystemText/GameTextUI')
    row = gametext.get_row(95080)
    row.m_gametext[0] = row.m_gametext[0].replace('Sazantos will be removed as a companion.',
                                                  "Sazantos will still be removed as a companion\n in the randomizer!\nYou can get him back just before the Or'galdera fight.")

def initialize_el():

    # Delete El's second recruitment
    table = Mod.load_table('Event/VBoss/B04_05/EvB04_05_02c')
    row = table.get_row(82)
    assert row.m_Command == 10029
    assert row.m_OptAry[0] == '43'
    table.del_row(82)

    table = Mod.load_table('Event/VBoss/B04_03/EvB04_03_04b')
    dup = table.duplicate(123)
    assert dup.m_Command == 10029
    assert dup.m_OptAry[0] == '43'
    dup.m_Command = 5515
    dup.m_OptAry[0] = '950201' # El's UniqueID
    dup.m_OptAry[1] = ''
    dup.m_OptAry[2] = ''
    dup.m_OptAry[3] = ''
    dup.m_OptAry[4] = ''
    dup.m_OptAry[5] = ''
    dup.m_OptAry[6] = ''
    table.reset_ids()

    row = table.get_row(123)
    assert row.m_Command == 10029
    assert row.m_OptAry[0] == '43'

    row = table.get_row(124)
    assert row.m_Command == 5515
    assert row.m_OptAry[0] == '950201'

    ### THIS HAS NO EFFECT ON KEEPING EL!!!
    ### HER REMOVAL MUST BE HARDCODED SOMEWHERE ELSE
    # table = Mod.load_table('Event/VBoss/B04_05/EvB04_05_02b')
    # row = table.get_row(89)
    # assert row.m_Command == 10030
    # assert row.m_CharaDataId == 521
    # table.del_row(89)


def initialize_wishvale_recruits():
    # Phenn
    table = Mod.load_table('Event/VTown/T01_01/EvT01_01_10')
    dup = table.duplicate(142)
    row = table.get_row(142)
    assert dup.m_Command == 5515
    assert dup.m_OptAry[0] == '910905'
    assert dup.m_OptAry[1] == '1001'
    row.m_OptAry[1] = '1' # Phenn's replacement should not end up in the tavern
    table.reset_ids()
    testrow0 = table.get_row(142)
    testrow1 = table.get_row(143)
    assert testrow0.m_Command == 5515
    assert testrow0.m_OptAry[0] == '910905'
    assert testrow0.m_OptAry[1] == '1'
    assert testrow1.m_Command == 5515
    assert testrow1.m_OptAry[0] == '910905'
    assert testrow1.m_OptAry[1] == '1001'

    # Laurana
    table = Mod.load_table('Event/VTown/T05_01/EvT05_01_13')
    dup = table.duplicate(82)
    row = table.get_row(82)
    assert dup.m_Command == 5515
    assert dup.m_OptAry[0] == '911206'
    assert dup.m_OptAry[1] == '1031'
    row.m_OptAry[1] = '1'
    table.reset_ids()
    testrow0 = table.get_row(82)
    testrow1 = table.get_row(83)
    assert testrow0.m_Command == 5515
    assert testrow0.m_OptAry[0] == '911206'
    assert testrow0.m_OptAry[1] == '1'
    assert testrow1.m_Command == 5515
    assert testrow1.m_OptAry[0] == '911206'
    assert testrow1.m_OptAry[1] == '1031'

    # Stia
    table = Mod.load_table('Event/VTown/T00_01/EvT00_01_30')
    dup = table.duplicate(260)
    row = table.get_row(260)
    assert dup.m_Command == 5515
    assert dup.m_OptAry[0] == '940204'
    assert dup.m_OptAry[1] == '1000'
    row.m_OptAry[1] = '1'
    table.reset_ids()
    testrow0 = table.get_row(260)
    testrow1 = table.get_row(261)
    assert testrow0.m_Command == 5515
    assert testrow0.m_OptAry[0] == '940204'
    assert testrow0.m_OptAry[1] == '1'
    assert testrow1.m_Command == 5515
    assert testrow1.m_OptAry[0] == '940204'
    assert testrow1.m_OptAry[1] == '1000'

    table = Mod.load_table('Npc/NpcSetList_TP_Other_N0_9002_A1')
    row = table.get_row(99601)
    assert row.m_TrigConditionID[0] == 992125
    row.m_TrigConditionID[0] = 991692 # Flag from Quest/QuestTrigCondition for stia unique sprite 940204

    # Ludo
    # Join and wish are in different files
    # Move replacement's wish to the same file as join
    table = Mod.load_table('Event/VTown/T03_01/EvT03_01_04c')
    dup = table.duplicate(109)
    row = table.get_row(109)
    assert row.m_Command == 10029
    assert row.m_OptAry[0] == '12'
    assert row.m_OptAry[1] == ''
    assert row.m_OptAry[2] == '0'
    assert row.m_OptAry[3] == '0'
    assert row.m_OptAry[4] == '1'
    assert row.m_OptAry[5] == '1'
    assert row.m_OptAry[6] == '0'
    dup.m_Command = 5515
    dup.m_OptAry[0] = '910302'
    dup.m_OptAry[1] = '1'
    dup.m_OptAry[2] = ''
    dup.m_OptAry[3] = ''
    dup.m_OptAry[4] = ''
    dup.m_OptAry[5] = ''
    dup.m_OptAry[6] = ''
    table.reset_ids()
    testrow0 = table.get_row(109)
    testrow1 = table.get_row(110)
    assert testrow0.m_Command == 10029
    assert testrow0.m_OptAry[0] == '12'
    assert testrow0.m_OptAry[1] == ''
    assert testrow0.m_OptAry[2] == '0'
    assert testrow0.m_OptAry[3] == '0'
    assert testrow0.m_OptAry[4] == '1'
    assert testrow0.m_OptAry[5] == '1'
    assert testrow0.m_OptAry[6] == '0'
    assert testrow1.m_Command == 5515
    assert testrow1.m_OptAry[0] == '910302'
    assert testrow1.m_OptAry[1] == '1'



def load_data(include_el, include_sazantos):
    data = {}

    data['Phenn'] = JoinRows('Phenn', 10905)\
        .add_event_join('Event/VTown/T01_01/EvT01_01_10', 138)\
        .add_event_wish('Event/VTown/T01_01/EvT01_01_10', 142)\
        .add_npc_tutorial('Npc/NpcSetList_TP_Other_N0_9002_A1', 99531)\
        .add_tutorial('Event/VTutorial/EvTutorial_521', 1)

    data['Viator'] = JoinRows('Viator', 10101)\
        .add_event_join('Event/VJoin/EvJ10101_01_02a', 45)\
        .add_event_wish('Event/VJoin/EvJ10101_01_02a', 46)\
        .add_npc_tutorial('Npc/NpcSetList_TP_Forest_N0_1001_A1', 80666)\
        .add_tutorial('Event/VTutorial/EvTutorial_513', 6)\
        .add_npc_sprite('Npc/NpcSetList_TP_Forest_N0_1001_A1', 80669)

    data['Reime'] = JoinRows('Reime', 10201)\
        .add_event_join('Event/VJoin/EvJ10201_01_06', 31)\
        .add_event_wish('Event/VJoin/EvJ10201_01_06', 32)\
        .add_npc_tutorial('Npc/NpcSetList_TP_Forest_N0_2001_D1', 35)\
        .add_tutorial('Event/VTutorial/EvTutorial_514', 6)\
        .add_npc_sprite('Npc/NpcSetList_TP_Forest_N0_2001_D1', 33)\

    data['Ludo'] = JoinRows('Ludo', 10302)\
        .add_event_join('Event/VTown/T03_01/EvT03_01_04c', 109)\
        .add_event_wish('Event/VTown/T03_01/EvT03_01_04c', 110)\
        .add_npc_tutorial('Npc/NpcSetList_DP_Desert_N0_1009_A1', 15)\
        .add_tutorial('Event/VTutorial/EvTutorial_515', 1)\
        .add_npc_sprite('Npc/NpcSetList_TP_Desert_N0_1001_A1', 380)

    data['Carinda'] = JoinRows('Carinda', 10402)\
        .add_event_join('Event/VJoin/EvJ10402_01_06a', 42)\
        .add_event_wish('Event/VJoin/EvJ10402_01_06a', 43)\
        .add_npc_tutorial('Npc/NpcSetList_TP_River_N0_2001_A1', 151)\
        .add_tutorial('Event/VTutorial/EvTutorial_516', 6)\
        .add_npc_sprite('Npc/NpcSetList_TP_River_N0_2001_A1', 137)\
        .add_npc_sprite('Npc/NpcSetList_FP_River_N0_2001_A1', 17, 22)

    data['Celsus'] = JoinRows('Celsus', 10503)\
        .add_event_join('Event/VJoin/EvJ10503_01_02a', 97)\
        .add_event_wish('Event/VJoin/EvJ10503_01_02a', 98)\
        .add_npc_tutorial('Npc/NpcSetList_TP_Forest_N0_1001_B1', 246)\
        .add_tutorial('Event/VTutorial/EvTutorial_517', 6)\
        .add_npc_sprite('Npc/NpcSetList_TP_Forest_N0_1001_B1', 235, 236, 237)

    data['Heidne'] = JoinRows('Heidne', 10603)\
        .add_event_join('Event/VJoin/EvJ10603_01_06', 35)\
        .add_event_wish('Event/VJoin/EvJ10603_01_06', 36)\
        .add_npc_tutorial('Npc/NpcSetList_FP_Forest_N0_9001_A1', 99049)\
        .add_tutorial('Event/VTutorial/EvTutorial_518', 6)\
        .add_npc_sprite('Npc/NpcSetList_FP_Snow_N0_2001_A1', 19)\
        .add_npc_sprite('Npc/NpcSetList_FP_Forest_N0_9001_A1', 99038)

    data['Esperre'] = JoinRows('Esperre', 10704)\
        .add_event_join('Event/VJoin/EvJ10704_01_04', 33)\
        .add_event_wish('Event/VJoin/EvJ10704_01_04', 34)\
        .add_npc_tutorial('Npc/NpcSetList_TP_Desert_N0_2001_A1', 104)\
        .add_tutorial('Event/VTutorial/EvTutorial_519', 6)\
        .add_npc_sprite('Npc/NpcSetList_TP_Desert_N0_2001_A1', 94)\
        .add_npc_sprite('Npc/NpcSetList_FP_Desert_N0_2001_A1', 27, 30)

    data['Macy'] = JoinRows('Macy', 10804)\
        .add_event_join('Event/VJoin/EvJ10804_01_04a', 29)\
        .add_event_wish('Event/VJoin/EvJ10804_01_04a', 30)\
        .add_npc_tutorial('Npc/NpcSetList_TP_Snow_N0_1001_B1', 10094)\
        .add_tutorial('Event/VTutorial/EvTutorial_520', 6)\
        .add_npc_sprite('Npc/NpcSetList_TP_Snow_N0_1001_A1', 99008)\
        .add_npc_sprite('Npc/NpcSetList_TP_Snow_N0_1001_B1', 10080, 10081, 10082)

    data['Delitia'] = JoinRows('Delitia', 11005)\
        .add_event_join('Event/VJoin/EvJ11005_01_02', 31)\
        .add_event_wish('Event/VJoin/EvJ11005_01_02', 32)\
        .add_npc_tutorial('Npc/NpcSetList_TP_Snow_N0_1001_A1', 99028)\
        .add_tutorial('Event/VTutorial/EvTutorial_522', 6)

    data['Pius'] = JoinRows('Pius', 11106)\
        .add_event_join('Event/VJoin/EvJ11106_01_03a', 30)\
        .add_event_join('Event/VJoin/EvJ11106_01_03b', 29)\
        .add_event_wish('Event/VJoin/EvJ11106_01_03a', 31)\
        .add_event_wish('Event/VJoin/EvJ11106_01_03b', 30)\
        .add_npc_tutorial('Npc/NpcSetList_TP_Cliff_N0_1001_A1', 532)\
        .add_npc_tutorial('Npc/NpcSetList_TP_Other_N0_9002_A1', 99622)\
        .add_tutorial('Event/VTutorial/EvTutorial_523', 6)\
        .add_npc_sprite('Npc/NpcSetList_TP_Cliff_N0_1001_A1', 494, 495, 496)

    data['Laurana'] = JoinRows('Laurana', 11206, tutorial=991672)\
        .add_event_join('Event/VTown/T05_01/EvT05_01_13', 80)\
        .add_event_wish('Event/VTown/T05_01/EvT05_01_13', 82)\
        .add_tutorial('Event/VTutorial/EvTutorial_305', 3)

    data['Xerc'] = JoinRows('Xerc', 11307)\
        .add_event_join('Event/VJoin/EvJ11307_01_05', 46)\
        .add_event_wish('Event/VJoin/EvJ11307_01_05', 47)\
        .add_npc_tutorial('Npc/NpcSetList_TP_Sea_N0_2001_D1', 73)\
        .add_tutorial('Event/VTutorial/EvTutorial_525', 6)\
        .add_npc_sprite('Npc/NpcSetList_TP_Sea_N0_2001_B1', 102)\
        .add_npc_sprite('Npc/NpcSetList_TP_Sea_N0_2001_C1', 11, 12)\
        .add_npc_sprite('Npc/NpcSetList_TP_Sea_N0_2001_D1', 70)

    data['Alexia'] = JoinRows('Alexia', 11407)\
        .add_event_join('Event/VJoin/EvJ11407_01_02a', 30)\
        .add_event_wish('Event/VJoin/EvJ11407_01_02a', 31)\
        .add_npc_tutorial('Npc/NpcSetList_TP_Plain_N0_1001_A1', 80863)\
        .add_tutorial('Event/VTutorial/EvTutorial_526', 6)

    data['Goodwin'] = JoinRows('Goodwin', 11508)\
        .add_event_join('Event/VJoin/EvJ11508_01_03', 46)\
        .add_event_wish('Event/VJoin/EvJ11508_01_03', 47)\
        .add_npc_tutorial('Npc/NpcSetList_DP_Sea_N0_9001_D1', 9)\
        .add_tutorial('Event/VTutorial/EvTutorial_527', 6)

    data['Saoirse'] = JoinRows('Saoirse', 11608)\
        .add_event_join('Event/VJoin/EvJ11608_01_03', 35)\
        .add_event_wish('Event/VJoin/EvJ11608_01_03', 36)\
        .add_npc_tutorial('Npc/NpcSetList_TP_Plain_N0_1001_A1', 80864)\
        .add_tutorial('Event/VTutorial/EvTutorial_528', 6)

    data['Olberic'] = JoinRows('Olberic', 20101)\
        .add_event_join('Event/VJoin/EvJ20101_01_05', 30)\
        .add_event_wish('Event/VJoin/EvJ20101_01_05', 31)\
        .add_npc_tutorial('Npc/NpcSetList_TP_Mount_N0_1002_A1', 217)\
        .add_tutorial('Event/VTutorial/EvTutorial_529', 6)\
        .add_npc_sprite('Npc/NpcSetList_TP_Mount_N0_1002_A1', 203)

    data['Tressa'] = JoinRows('Tressa', 20202)\
        .add_event_join('Event/VJoin/EvJ20202_01_06', 72)\
        .add_event_wish('Event/VJoin/EvJ20202_01_06', 73)\
        .add_npc_tutorial('Npc/NpcSetList_TP_Sea_N0_1001_A1', 358)\
        .add_tutorial('Event/VTutorial/EvTutorial_530', 6)\
        .add_npc_sprite('Npc/NpcSetList_TP_Sea_N0_1001_A1', 322)

    data['Therion'] = JoinRows('Therion', 20303)\
        .add_event_join('Event/VJoin/EvJ20303_01_04', 32)\
        .add_event_wish('Event/VJoin/EvJ20303_01_04', 33)\
        .add_npc_tutorial('Npc/NpcSetList_TP_Cliff_N0_1001_A1', 533)\
        .add_tutorial('Event/VTutorial/EvTutorial_531', 6)\
        .add_npc_sprite('Npc/NpcSetList_TP_Cliff_N0_1001_A1', 499)

    data['Alfyn'] = JoinRows('Alfyn', 20404)\
        .add_event_join('Event/VJoin/EvJ20404_01_05', 32)\
        .add_event_wish('Event/VJoin/EvJ20404_01_05', 33)\
        .add_npc_tutorial('Npc/NpcSetList_TP_River_N0_1001_A1', 534)\
        .add_tutorial('Event/VTutorial/EvTutorial_532', 6)\
        .add_npc_sprite('Npc/NpcSetList_TP_River_N0_1001_A1', 298)

    data["H'aanit"] = JoinRows('Hannit', 20505)\
        .add_event_join('Event/VJoin/EvJ20505_01_04', 38)\
        .add_event_wish('Event/VJoin/EvJ20505_01_04', 39)\
        .add_npc_tutorial('Npc/NpcSetList_TP_Forest_N0_2001_A1', 95)\
        .add_tutorial('Event/VTutorial/EvTutorial_533', 6)\
        .add_npc_sprite('Npc/NpcSetList_TP_Forest_N0_2001_A1', 89)

    data['Ophilia'] = JoinRows('Ophilia', 20606)\
        .add_event_join('Event/VJoin/EvJ20606_01_04a', 34)\
        .add_event_wish('Event/VJoin/EvJ20606_01_04a', 35)\
        .add_event_join('Event/VJoin/EvJ20606_01_04b', 32)\
        .add_event_wish('Event/VJoin/EvJ20606_01_04b', 33)\
        .add_npc_tutorial('Npc/NpcSetList_TP_Snow_N0_2001_A1', 102)\
        .add_npc_tutorial('Npc/NpcSetList_TP_Snow_N0_2001_B1', 189)\
        .add_tutorial('Event/VTutorial/EvTutorial_534', 6)\
        .add_npc_sprite('Npc/NpcSetList_TP_Snow_N0_2001_B1', 28, 29, 187)

    data['Cyrus'] = JoinRows('Cyrus', 20707)\
        .add_event_join('Event/VJoin/EvJ20707_01_06', 32)\
        .add_event_wish('Event/VJoin/EvJ20707_01_06', 33)\
        .add_npc_tutorial('Npc/NpcSetList_TP_Plain_N0_2001_D1', 37)\
        .add_tutorial('Event/VTutorial/EvTutorial_535', 6)\
        .add_npc_sprite('Npc/NpcSetList_TP_Plain_N0_2001_D1', 32, 33, 34, 35)

    data['Primrose'] = JoinRows('Primrose', 20808)\
        .add_event_join('Event/VJoin/EvJ20808_01_03', 30)\
        .add_event_wish('Event/VJoin/EvJ20808_01_03', 31)\
        .add_npc_tutorial('Npc/NpcSetList_TP_Desert_N0_1001_A1', 399)\
        .add_tutorial('Event/VTutorial/EvTutorial_536', 6)

    data['Bargello'] = JoinRows('Bargello', 30103)\
        .add_event_join('Event/VBoss/B08_02/EvB08_02_09b', 126)\
        .add_event_wish('Event/VBoss/B08_02/EvB08_02_09b', 127)\
        .add_npc_tutorial('Npc/NpcSetList_TP_Forest_N0_1001_A1', 80675)\
        .add_tutorial('Event/VTutorial/EvTutorial_537', 6)

    data['Alaune'] = JoinRows('Alaune', 30207)\
        .add_event_join('Event/VBoss/B08_03/EvB08_03_16a', 22)\
        .add_event_wish('Event/VBoss/B08_03/EvB08_03_16a', 23)\
        .add_npc_tutorial('Npc/NpcSetList_TP_Cliff_N0_2002_G1', 39)\
        .add_tutorial('Event/VTutorial/EvTutorial_538', 6)

    data['Richard'] = JoinRows('Richard', 30301)\
        .add_event_join('Event/VBoss/B08_01/EvB08_01_13a', 25)\
        .add_event_wish('Event/VBoss/B08_01/EvB08_01_13a', 26)\
        .add_npc_tutorial('Npc/NpcSetList_TP_Cliff_N0_2002_G1', 40)\
        .add_tutorial('Event/VTutorial/EvTutorial_539', 6)

    data['Solon'] = JoinRows('Solon', 30407, tutorial=991688)\
        .add_event_join('Event/VBoss/B08_05/EvB08_05_13', 27)\
        .add_event_wish('Event/VBoss/B08_05/EvB08_05_13', 29)\
        .add_npc_tutorial('Npc/NpcSetList_DP_Cliff_N0_1003_B1', 288)\
        .add_tutorial('Event/VTutorial/EvTutorial_540', 1)

    data['Eltrix'] = JoinRows('Eltrix', 30501, tutorial=991689)\
        .add_event_join('Event/VBoss/B08_05/EvB08_05_13', 28)\
        .add_event_wish('Event/VBoss/B08_05/EvB08_05_13', 30)\
        .add_npc_tutorial('Npc/NpcSetList_DP_Cliff_N0_1003_B1', 288)\
        .add_tutorial('Event/VTutorial/EvTutorial_540', 2)

    data['Rondo'] = JoinRows('Rondo', 30701)\
        .add_event_join('Event/VBoss/B08_04/EvB08_04_23', 22)\
        .add_event_wish('Event/VBoss/B08_04/EvB08_04_23', 23)\
        .add_npc_tutorial('Npc/NpcSetList_DP_Mount_N0_1001_C1', 18)\
        .add_tutorial('Event/VTutorial/EvTutorial_542', 6)

    data['Tatloch'] = JoinRows('Tatloch', 30808)\
        .add_event_join('Event/VBoss/B08_04/EvB08_04_02c', 80)\
        .add_event_wish('Event/VBoss/B08_04/EvB08_04_02c', 81)\
        .add_npc_tutorial('Npc/NpcSetList_DP_Cliff_N0_1003_B1', 289)\
        .add_tutorial('Event/VTutorial/EvTutorial_543', 6)

    # data['Stia'] = JoinRows('Stia', 40204, tutorial=991692)\
    data['Stia'] = JoinRows('Stia', 40204)\
        .add_event_join('Event/VTown/T00_01/EvT00_01_30', 263)\
        .add_event_wish('Event/VTown/T00_01/EvT00_01_30', 260)\
        .add_npc_tutorial('Npc/NpcSetList_TP_Other_N0_9002_A1', 99601)\
        .add_tutorial('Event/VTutorial/EvTutorial_556', 2)

    if include_sazantos:
        data['Sazantos'] = JoinRows('Sazantos', 50101)\
            .add_event_join('Event/VBoss/B04_00/EvB04_00_00_010csb', 62)\
            .add_event_wish('Event/VBoss/B04_00/EvB04_00_00_010csb', 63)\
            .add_npc_tutorial('Npc/NpcSetList_FP_Forest_N0_9001_A1', 99046)\
            .add_tutorial('Event/VTutorial/EvTutorial_545', 6)

    if include_el:
        data['El'] = JoinRows('El', 50201)\
            .add_event_join('Event/VBoss/B04_03/EvB04_03_04b', 123)\
            .add_event_wish('Event/VBoss/B04_03/EvB04_03_04b', 124)\
            .add_npc_tutorial('Npc/NpcSetList_TP_Cliff_N0_1001_B1', 134)\
            .add_tutorial('Event/VTutorial/EvTutorial_546', 6)

    data['Isla'] = JoinRows('Isla', 60107)\
        .add_event_join('Event/VJoin/EvJ60107_01_03', 28)\
        .add_event_wish('Event/VJoin/EvJ60107_01_03', 29)\
        .add_npc_tutorial('Npc/NpcSetList_DP_Sea_N0_2002_B3', 24)\
        .add_tutorial('Event/VTutorial/EvTutorial_547', 1)\
        .add_npc_sprite('Npc/NpcSetList_DP_Sea_N0_2002_B3', 21)

    return data


def finalize_wishvale_recruits(data, moved_to):
    data[moved_to['Phenn']].delete_event_wish()
    data[moved_to['Laurana']].delete_event_wish()
    data[moved_to['Stia']].delete_event_wish()
    data[moved_to['Ludo']].delete_event_wish()


def finalize_duo_recruits(data, replacements, vanilla):
    data['Solon'].set_tutorial_flag(vanilla[replacements['Solon']].npc_tutorial, 0)
    data['Eltrix'].set_tutorial_flag(vanilla[replacements['Eltrix']].npc_tutorial, 1)


def finalize_sazantos(data, moved_to):
    pass
    # # # Do not allow Sazantos into Wishvale
    # # data[moved_to['Sazantos']].delete_event_wish()
    # if moved_to['Sazantos'] != 'Sazantos':
    #     data[moved_to['Sazantos']].delete_tutorial_popup()


def finalize_el(data, moved_to):
    # Do not allow El into Wishvale
    data[moved_to['El']].delete_event_wish()


def finalize_sprites(data):
    # Make sure sprites other than those used in Wishvale are used elsewhere
    data['Viator'].npc_sprite = 10002646
    data['Reime'].npc_sprite = 10002365
    data['Ludo'].npc_sprite = 10002368
    data['Carinda'].npc_sprite = 10002371
    data['Celsus'].npc_sprite = 10002374
    data['Heidne'].npc_sprite = 10002497
    data['Esperre'].npc_sprite = 10002380
    data['Macy'].npc_sprite = 10002383
    data['Pius'].npc_sprite = 10002392
    data['Xerc'].npc_sprite = 10002398
    data['Olberic'].npc_sprite = 10002410
    data['Alfyn'].npc_sprite = 10002419
    data["H'aanit"].npc_sprite = 10002422
    data['Ophilia'].npc_sprite = 10002425
    data['Cyrus'].npc_sprite = 10002428
    data['Therion'].npc_sprite = 10002416
    data['Tressa'].npc_sprite = 10002413
    data['Isla'].npc_sprite = 10002461
