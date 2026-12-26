import csv
import json
import random
import copy

from abc import ABC, abstractmethod
from dataclasses import dataclass, fields
from enum import Enum

from databases import get_item_data, get_map_data, ItemType
from pak import Mod
from rando import Rando
from utility import get_filename

DEBUG_PRINTOUTS = False

# Not urgent as they're pretty late game,
# but good to know anyway
missable_chests = set([
    # Castle Edoras
    7061,
    7062,
    7063,
    7167,
    7168,
    # Castle Edoras: Upper Floor
    7070,
    7071,
    7072,
    7073,
    # Middlesea during Bestower of Power
    10856,
    10857,
    10858,
    10859,
    # Hermitia's Manse
    31,
    # Hermitia's Former Manse (not sure if this is missable or not; is
    # it the same as 31 but with a different item? Likely not, but labelled
    # as missable just in case)
    10683,
])

missable_slots = set([
    10000429, # Emberglow: Father Monaris
    10000650, # Emberglow: Father Taigan
    10000650, # Flamesgrace Cathedral: Father Taigan
    10000651, # Emberglow: Miza
    10000427, # Emberglow: Phina
    10000927, # Emberglow: Rinyuu
    10000114, # Emberglow: East District: Frail Boy
    10000451, # Flamesgrace Cathedral: Phina
    10002515, # Shepherds Rock: Castle Square: Peddler of Diverse Goods
    10002655, # Clearbrook: Bewildered Angler
    10000711, # Donescu: Military Scholar
    10000054, # Valore: Flower Girl
    10000425, # Valore: Fra (before Bestower of Wealth)
    10000009, # Valore: Taciturn Bodyguard
    10000426, # Valore: Main Boulevard: Rosso (before Bestower of Wealth)
    10001351, # Wishvale (Prologue): Ander
    10001358, # Wishvale (Prologue): Basil
    10001346, # Wishvale (Prologue): Deacon Laurana
    10001354, # Wishvale (Prologue): Illian
    10001352, # Wishvale (Prologue): Jasper
    10001344, # Wishvale (Prologue): Lavore the Carpenter
    10001353, # Wishvale (Prologue): Lila
    10001349, # Wishvale (Prologue): Lutus
    10001350, # Wishvale (Prologue): Margot
    10001350, # Wishvale (Prologue): Margot
    10002202, # Wishvale (Prologue): Nellum
    10001355, # Wishvale (Prologue): Olive
    10001355, # Wishvale (Prologue): Olive
    10001355, # Wishvale (Prologue): Olive
    10001345, # Wishvale (Prologue): Priestess Yaya
    10002204, # Wishvale (Prologue): Tyme
    10001341, # Wishvale (Prologue): Watch Captain Fried
    10001357, # Wishvale (Prologue): Watchman Karan
    10001342, # Wishvale (Prologue): Yusia
])

duplicate_npcs = {
    # Pierro
    10000424: [10001311],
}

class PathAction(Enum):
    CONTEND = 0
    PURCHASE = 1
    ENTREAT = 2

npcs_path_actions = {
    # Berecain Village Chief
    10001148: PathAction.ENTREAT, # wrong build as Contend
    # Old Storyteller, Victors Hollow: Old Quarter
    10000490: PathAction.ENTREAT, # wrong build as Contend
    # Once-Famous Actress, Altasdam
    10000978: PathAction.ENTREAT, # wrong build as Contend
}

skip_npcs = [
    # Has 2 npcs, possibly with different items; just skip the first
    # which is mandatory for progression
    10000054, # Flower Girl, Entreat, Valore, Bestower of Wealth (Prologue)
    # Frail Boy only available around Macy's recruitment.
    # He has the Embershroom Bed, which apparently can be collected later at
    # a collection point, even if the player did not Inquire.
    10000114, # Frail Boy, Inquire / Entreat, Emberglow
]

skip_items = [
    # TODO: consider skipping slots rather than items
    # (possible issue with that is if any of these NPCs have
    # more than 1 slot; but I don't think they do)
    # TODO: ensure all these items are unique
    150330, # Vacuum Slice Mastery -- contend with Watch Captain Fried
    90109, # Liber Magicae Alexiae -- recruit Alexiae
    300405, # Aqeeq -- recruit Delitia
    300406, # Prince of Thieves Necklace -- recruit Therion
    #
    150105, # Spurning Ribbon
    199139, # Eerie Statue
    #
    150175, # Embershroom Bed -- Start of game or Frail Boy
]


class Items(Rando):
    def __init__(self, settings):
        self._shuffle = settings['shuffle_chests'] or settings['shuffle_npc']

        # Slots to shuffle
        self._shuffle_chests = settings['shuffle_chests']
        self._shuffle_npc = settings['shuffle_npc']

        # Items to include
        self._include_equipment = settings['shuffle_include_equipment']
        self._include_runes = settings['shuffle_include_runes']

        self._include_seeds = settings['shuffle_include_seeds']
        self._include_livestock = settings['shuffle_include_livestock']
        self._include_recipes = settings['shuffle_include_recipes']
        self._include_trade_goods = settings['shuffle_include_trade_goods']

        self._include_music = settings['shuffle_include_music_scores']
        self._include_sell_only = settings['shuffle_include_sell_only']
        self._include_blueprints = settings['shuffle_include_blueprints']
        self._include_materials = settings['shuffle_include_materials']
        self._include_nuts = settings['shuffle_include_nuts']
        self._include_food = settings['shuffle_include_food']
        self._include_misc = settings['shuffle_include_misc']

        # Item pools
        self._shuffle_separately_equipment = self._include_equipment and settings['shuffle_separately_equipment']
        self._shuffle_separately_runes = self._include_runes and settings['shuffle_separately_runes']

        self._shuffle_separately_seeds = self._include_seeds and settings['shuffle_separately_seeds']
        self._shuffle_separately_livestock = self._include_livestock and settings['shuffle_separately_livestock']
        self._shuffle_separately_recipes = self._include_recipes and settings['shuffle_separately_recipes']
        self._shuffle_separately_trade_goods = self._include_trade_goods and settings['shuffle_separately_trade_goods']

        self._shuffle_separately_music = self._include_music and settings['shuffle_separately_music_scores']
        self._shuffle_separately_sell_only = self._include_sell_only and settings['shuffle_separately_sell_only']
        self._shuffle_separately_blueprints = self._include_blueprints and settings['shuffle_separately_blueprints']
        self._shuffle_separately_materials = self._include_materials and settings['shuffle_separately_materials']
        self._shuffle_separately_nuts = self._include_nuts and settings['shuffle_separately_nuts']
        self._shuffle_separately_food = self._include_food and settings['shuffle_separately_food']
        self._shuffle_separately_misc = self._include_misc and settings['shuffle_separately_misc']

        self.slots_treasures = None
        self.slots_path_actions = None

    def run(self):
        if not self._shuffle:
            return

        # Get all possible slots
        self.treasures = load_treasures()
        self.npcs = load_npcs(self.treasures) # treasures needed for collections

        self.slots_path_actions = []
        for npc in self.npcs.values():
            if not npc.is_active():
                continue
            self.slots_path_actions += npc.build_slots_collection()
            self.slots_path_actions += npc.build_slots_information()
            self.slots_path_actions += npc.build_slots_for_items() # Combat, Entreat, Purhcase

        self.slots_treasures = list(filter(lambda x: x.is_active(), self.treasures.values()))

        def set_vanilla_item(slots):
            for slot in slots:
                slot.set_vanilla()

        set_vanilla_item(self.slots_treasures)
        set_vanilla_item(self.slots_path_actions)

        slots = []
        def add_to_slots(full_slots):
            for slot in full_slots:

                npc_ids = set([npc.m_id for npc in slot._npcs])
                if npc_ids.intersection(skip_npcs):
                    continue

                if self._include(slot.item):
                    slots.append(slot)

        if self._shuffle_npc:
            add_to_slots(self.slots_path_actions)

        if self._shuffle_chests:
            for slot in self.slots_treasures:
                # Skip material farming treasures
                if slot.is_green_sparkle or slot.is_ocean_sparkle:
                    continue
                if self._include(slot.item):
                    slots.append(slot)

        def are_separate(attr, slot, candidate):
            both = getattr(slot.item, attr) and getattr(candidate, attr)
            neither = not getattr(slot.item, attr) and not getattr(candidate, attr)
            return both or neither

        shuffle_separately = []
        if self._shuffle_separately_equipment:
            shuffle_separately.append(lambda *args: are_separate('is_equipment', *args))
        if self._shuffle_separately_runes:
            shuffle_separately.append(lambda *args: are_separate('is_rune', *args))
        if self._shuffle_separately_seeds:
            shuffle_separately.append(lambda *args: are_separate('is_seed', *args))
        if self._shuffle_separately_livestock:
            shuffle_separately.append(lambda *args: are_separate('is_livestock', *args))
        if self._shuffle_separately_recipes:
            shuffle_separately.append(lambda *args: are_separate('is_recipe', *args))
        if self._shuffle_separately_trade_goods:
            shuffle_separately.append(lambda *args: are_separate('is_trade_goods', *args))
        if self._shuffle_separately_music:
            shuffle_separately.append(lambda *args: are_separate('is_music_score', *args))
        if self._shuffle_separately_sell_only:
            shuffle_separately.append(lambda *args: are_separate('is_sell_only', *args))
        if self._shuffle_separately_blueprints:
            shuffle_separately.append(lambda *args: are_separate('is_blueprint', *args))
        if self._shuffle_separately_materials:
            shuffle_separately.append(lambda *args: are_separate('is_material', *args))
        if self._shuffle_separately_nuts:
            shuffle_separately.append(lambda *args: are_separate('is_nut', *args))
        if self._shuffle_separately_food:
            shuffle_separately.append(lambda *args: are_separate('is_food', *args))
        if self._shuffle_separately_misc:
            shuffle_separately.append(lambda *args: are_separate('is_misc', *args))

        # Setup sampling weights
        candidates = [(s.ring, s.item) for s in slots]
        slots_weights = [(s, [False]*len(candidates)) for s in slots]
        for i, (s, w) in enumerate(slots_weights):
            for j, (c_ring, c_item) in enumerate(candidates):
                w[j] = s.is_candidate(c_item, c_ring, *shuffle_separately)
            assert sum(w) > 0, "NO VALID CANDIDATES FOR SLOT"

        # Shuffle
        slots_weights.sort(key=lambda x: sum(x[1]))
        while True:
            unused = [True] * len(candidates)
            idx = list(range(len(candidates)))
            for i, (slot, wts) in enumerate(slots_weights):
                w = [ui and wi for ui, wi in zip(unused, wts)]
                print(i, slot.ring, sum(wts), sum(w))
                assert sum(w) > 0
                j = random.sample(idx, counts=w, k=1)[0]
                _, c_item = candidates[j]
                slot.item = c_item
                unused[j] = False

            # Confirm beatable
            count_trade_goods = 0
            count_crops = 0
            count_cow = 0
            all_slots = self.slots_path_actions + self.slots_treasures
            for slot in all_slots:
                # Need 3 trade goods in Wishvale Lv. 4
                if slot.ring <= 2 and not slot.is_missable:
                    count_trade_goods += slot.item.is_trade_goods
                    count_crops += slot.item.is_seed
                    count_cow += slot.item.get_name() == 'Cow'
            assert count_cow <= 1

            # Requirements
            all_req_met = True
            all_req_met &= count_trade_goods >= 3
            all_req_met &= count_trade_goods >= 7
            all_req_met &= count_cow == 1
            if all_req_met:
                break
            else:
                import pudb
                pudb.set_trace()

    def _include(self, item):
        if item.item_id in skip_items:
            return False

        # Only allow specific key items
        if item.item_type == ItemType.VALUABLES:
            ## THESE AREN'T TESTED BUT PRESUMABLY DIFFICULT
            # if item.is_crested_key:
            #     return include_crested_keys
            # if item.is_letter_fragment:
            #     return include_letter_fragments
            if item.is_seed:
                assert not item.is_misc
                return self._include_seeds
            if item.is_livestock:
                assert not item.is_misc
                return self._include_livestock
            if item.is_music_score:
                assert not item.is_misc
                return self._include_music
            return False

        assert not item.is_seed
        assert not item.is_livestock
        assert not item.is_music_score

        # Only allow specific info
        if item.item_type == ItemType.INFORMATION:
            if item.is_recipe:
                assert not item.is_misc
                return self._include_recipes
            if item.is_trade_goods:
                assert not item.is_misc
                return self._include_trade_goods
            if item.is_blueprint:
                assert not item.is_misc
                return self._include_blueprints
            return False

        assert not item.is_recipe
        assert not item.is_trade_goods
        assert not item.is_blueprint

        if item.is_equipment:
            assert not item.is_misc
            return self._include_equipment

        # Mastery skills
        if item.item_type == ItemType.RUNES:
            assert not item.is_misc
            return self._include_runes
        assert not item.is_rune

        if item.is_sell_only:
            assert not item.is_misc
            return self._include_sell_only

        if item.is_material:
            assert not item.is_misc
            return self._include_materials

        if item.is_nut:
            assert not item.is_misc
            return self._include_nuts

        if item.is_food:
            assert not item.is_misc
            return self._include_food

        assert item.is_misc, item.get_name()
        print("MISC", item.item_type.name, item.get_name())
        return self._include_misc

    def dump_spoilers(self, out_path):
        if not self._shuffle:
            return

        def writer(slots, outfile, header):
            if not slots:
                return

            lines = []
            for slot in slots:
                lines += slot.get_lines()

            # Keep places like "Cragspear" and "Cragspear: Slums" together
            # and separate from "Cragspear Pass"
            lines.sort(key=lambda x: (x[0], x[1].replace(':', '\x00'), x[2]))

            output = open(out_path / outfile, 'w')
            csvwriter = csv.writer(output)
            prefix = ['Region', 'Location']
            suffix = ['Vanilla Item', 'Random Item']
            csvwriter.writerow(prefix + header + suffix)
            for line in lines:
                csvwriter.writerow(line)
            output.close()

        # Initially sort by path actions
        def sorter(slot):
            n = slot.__class__.__name__
            # Ensure Collection/Inquire is first
            if n in ['SlotItemInquire', 'SlotItemCollection']:
                return 0
            # Then the rest
            assert n in ['SlotItemContend', 'SlotItemEntreat', 'SlotItemPurchase']
            return 1
        self.slots_path_actions.sort(key=sorter)

        writer(self.slots_treasures, 'spoiler_items_chests.csv', ['Type'])
        writer(self.slots_path_actions, 'spoiler_items_path_actions.csv', ['Name', 'Path Action'])


def load_treasures():
    treasures_table = Mod.load_table('Object/TreasureBoxList')
    rewards_table = Mod.load_table('Object/TreasureBoxRewardList')

    items = get_item_data()
    treasures = dict()
    for t in treasures_table.iter_rows():
        try:
            r = rewards_table.get_row(t.m_Treasures[0])
        except:
            continue

        for i in range(10):
            if r.m_ItemId[i] not in items:
                break
        else:
            missable = t.m_id in missable_chests
            assert t.m_id not in treasures
            treasures[t.m_id] = Treasure(t, r, missable)

    return treasures

def load_npcs(treasures):
    npcs_table = Mod.load_table('Character/CharaNpcList')
    npcs = dict()

    # first get set of NPCs based on unique ids and chara ids
    for n in npcs_table.iter_rows():
        t = (n.m_UniqueID, n.m_CharaID)
        if t not in npcs:
            npcs[t] = NPC(*t)

    # Get set of collections possession info from npcs
    collections = dict()
    for n in npcs_table.iter_rows():
        if n.m_PossessionInfo > 0:
            if n.m_PossessionInfo not in collections:
                collections[n.m_PossessionInfo] = []
            t = (n.m_UniqueID, n.m_CharaID)
            collections[n.m_PossessionInfo].append(npcs[t])

    # Now handle map locations
    map_data = get_map_data()
    # All files from ../../../Octopath_Traveler0/Content/Local/DataBase/Npc/NpcSetList_[DFT]P*.uasset
    with open(get_filename('json/npc_set_list.json'), 'r') as file:
        filenames = json.load(file)

    # Build database of collection treasures
    collection_treasures = dict()

    quest_trig_table = Mod.load_table('Quest/QuestTrigCondition')
    flags_collection = dict()
    for row in quest_trig_table.iter_rows():
        if row.m_ItemID in collections:
            flags_collection[row.m_id] = row.m_ItemID

    label_dict = dict()
    for k, v in map_data.items():
        label_dict[v.label] = k

    for filename in filenames:
        map_label = 'Map_' + filename[15:].split('.')[0]

        # There are some errors in map data in these tables.
        # e.g. Famous Mason pointing to Clearbrook map while he is
        # actually in Shepherds Rock, or the treasures in Cyphlo being
        # mixed up with the Subterranean Arena.
        # Map_TP_Forest_N0_9002_A1, Map_TP_Cliff_N0_2002_F2,
        # and Map_TP_Cliff_N0_1001_B2 are not in the label
        # dict, while labels are inconsistent with filenames.
        # It proceeds anyway, but there could still be some
        # minor errors in the spoiler logs.
        def get_map(map_id):
            md = map_data[map_id]
            if md.label != map_label:
                if map_label in label_dict:
                    md = map_data[label_dict[map_label]]
                else:
                    print(f"WARNING: map_label {map_label} not in label_dict")
            return md

        table = Mod.load_table(filename[:-7])
        for row in table.iter_rows():

            if not hasattr(row, 'm_OwnerNPC'):
                print('Missing m_OwnerNPC', row.m_id, filename)
                continue

            if row.m_OwnerNPC > 0:
                try:
                    npc_row = npcs_table.get_row(row.m_OwnerNPC)
                except:
                    # Not all rows with npcs have an npc in the npc set list
                    # Presumably NPC is just for talking, not possible items
                    continue

                if row.m_MapID not in map_data:
                    print(f"Missing map_data m_MapID={row.m_MapID}, filename={filename}, m_OwnerNPC={row.m_OwnerNPC}")
                    print(row.__dict__)
                    # Confirm NPC has no use to us
                    assert npc_row.m_PossessionInfo == 0
                    for i in range(5):
                        assert npc_row.m_ItemID[i] == 0
                        assert npc_row.m_ItemNum[i] == 0
                    continue

                t = (npc_row.m_UniqueID, npc_row.m_CharaID)

                md = get_map(row.m_MapID)
                npcs[t].add_row(npc_row, md)
                npcs[t].is_animal = 991315 in row.m_TrigConditionID

            for trig_condition_id in row.m_TrigConditionID:
                if trig_condition_id in flags_collection:
                    c = flags_collection[trig_condition_id]
                    if c in collections and row.m_TreasureBox in treasures:
                        assert treasures[row.m_TreasureBox].treasure_effect == TreasureEffect.Blue_Sparkle
                        collection_treasures[c] = treasures[row.m_TreasureBox]
                        break

            if row.m_TreasureBox in treasures:
                md = get_map(row.m_MapID)
                treasures[row.m_TreasureBox].add_map_data(md)

    # Add treasures to npcs with collections
    for pinfo, treasure in collection_treasures.items():
        for npc in collections[pinfo]:
            npc.add_treasure(treasure)

    # Merge npcs with different chara ids
    for base, others in duplicate_npcs.items():
        base_npc = npcs_table.get_row(base)
        t_base = (base_npc.m_UniqueID, base_npc.m_CharaID)
        assert t_base in npcs
        for other in others:
            other_npc = npcs_table.get_row(other)
            t_other = (other_npc.m_UniqueID, other_npc.m_CharaID)
            assert t_other in npcs
            npcs[t_base].merge(npcs[t_other])
            del npcs[t_other]

    return npcs


def estimate_buy_value(item):
    item_list = Mod.load_table('Item/ItemList')
    row = item_list.get_row(item.item_id)
    if row.m_BuyValue > 0:
        return row.m_BuyValue
    if item.is_music_score:
        return 10000
    if item.is_blueprint:
        return 1000
    return 0

def calc_base_inf(ring, item, base_cost=None):
    assert ring <= 4

    if item.is_money:
        cost = item.number
    else:
        cost = estimate_buy_value(item)

    if base_cost is None:
        if item.is_accessory:
            base_cost = [100, 6000, 10000, 20000, 20000][ring]
        elif item.is_equipment:
            base_cost = [5000, 20000, 40000, 60000, 60000][ring]
        elif item.is_sell_only:
            base_cost = [100, 2000, 10000, 20000, 20000][ring]
        else:
            base_cost = [100, 1000, 10000, 10000, 10000][ring]

    factor = min(1.0, cost / base_cost)

    # ring 1: ranks 0-12
    # ring 2: 12 - 35
    # ring 3: 35 - 48
    # ring 4: 48 - 65
    if ring == 0:
        max_rank = 2 + random.randint(-1, 2)
    elif ring == 1:
        max_rank = 2 + 10 * factor + random.randint(-1, 2)
    elif ring == 2:
        max_rank = 15 + 20 * factor + random.randint(-2, 3)
    elif ring == 3:
        max_rank = 20 + 30 * factor + random.randint(-3, 7)
    elif ring == 3:
        max_rank = 30 + 30 * factor + random.randint(-4, 8)
    elif ring == 4:
        max_rank = 30 + 40 * factor + random.randint(-4, 8)

    max_rank = max(1, int(max_rank))
    inf_rank = max_rank - 20
    base_success = 10 * random.randint(1, 6)
    return base_success, inf_rank


class SlotItem(ABC):
    def __init__(self, map_data=None, is_animal=False, is_missable=False):
        self._map_data = map_data if map_data else []
        self._vanilla = None
        self._location_ring = None
        self._is_animal = is_animal
        self._is_missable = is_missable

    @property
    def is_animal(self):
        return self._is_animal

    @property
    def is_missable(self):
        return self._is_missable

    @property
    @abstractmethod
    def item(self):
        ...

    @item.setter
    @abstractmethod
    def item(self, value):
        ...

    @abstractmethod
    def get_lines(self):
        ...

    @property
    def ring(self):
        r = 10
        count_wishvale = 0
        for md in self._map_data:
            if 'Prologue' in md.location:
                assert md.ring == 0
                return 0
            elif md.location == 'Wishvale':
                count_wishvale += 1
            else:
                r = min(r, md.ring)

        # Access to unlocking speaking to animals is only guaranteed
        # by the start of Bestower of All
        if self._is_animal:
            r = max(r, 3)

        if count_wishvale == len(self._map_data):
            r = 2 # not sure what is best if only wishvale; likely rank when PC is recruited?

        return r

    def set_vanilla(self):
        assert self._vanilla is None
        self._vanilla = self.item

    def allow_money(self):
        return False

    def only_single(self):
        return False

    # Initial sorting should only replace similar items with each other
    # Rank/tier will be determined separately
    def is_candidate(self, item, ring, *callbacks):
        # Callbacks are based on options
        for callback in callbacks:
            if not callback(self, item):
                return False

        if item.is_money and not self.allow_money():
            return False

        # e.g. Information cannot be money, Firestones x5
        if item.number > 1 and self.only_single():
            return False

        if self.is_missable and item.item_type in [ItemType.INFORMATION, ItemType.VALUABLES]:
            return False

        if ring >= 3:
            if self.ring in [3, 4]:
                return True
        return self.ring == ring

# class Quest(Slot):
#     def __init__(self, quest, index, loc_index, label):
#         super(Quest, self).__init__()
#         self._quest = quest
#         self._index = index
#         self._loc_index = loc_index
#         self._label = label

#         assert 0 <= self._index < 3

#         maps = get_map_data()
#         assert self._loc_index in maps

#         items = get_item_data()
#         assert self._quest.m_TaskItemId[self._index] in items
#         assert self._quest.m_TaskItemNum[self._index] > 0

#     def allow_money(self):
#         return False

#     def is_active(self):
#         return True

#     @property
#     def ring(self):
#         return super().ring

#     def set_vanilla(self):
#         assert self._vanilla is None
#         self._vanilla = self.item

#     @property
#     def item(self):
#         return Item(self._quest.m_TaskItemId[self._index], self._quest.m_TaskItemNum[self._index])

#     @item.setter
#     def item(self, value):
#         assert self._vanilla == self.item
#         assert not value.is_money
#         self._quest.m_TaskItemId[self._index] = value.item_id
#         self._quest.m_TaskItemNum[self._index] = value.number

#     def get_line(self):
#         maps = get_map_data()
#         location = maps[self._loc_index]
#         return [location.region, location.location, self._label, '', '', self._vanilla.item_id, self._vanilla.get_name(), self._vanilla.item_type.name, self.item.item_id, self.item.get_name(), self.item.item_type.name]


class Treasure(SlotItem):
    def __init__(self, treasure, reward, missable):
        super(Treasure, self).__init__(is_missable=missable)
        self._treasure = treasure
        self._reward = reward
        self._from_collection = False

    @property
    def from_collection(self):
        return self._from_collection

    def set_from_collection(self):
        self._from_collection = True

    def is_active(self):
        return self._map_data and not self._from_collection

    def add_map_data(self, map_data):
        if map_data not in self._map_data:
            self._map_data.append(map_data)

    def is_valid(self):
        items = get_item_data()
        for item_id in self._reward.m_ItemId:
            if item_id == 0:
                break
            if item_id not in items:
                return False
        return True

    # should depend on location only
    @property
    def ring(self):
        loc_ring = super().ring
        if self.box_type in [BoxType.Blue_Chest, BoxType.Blue_Chest_Sea]: # blue, floating blue
            return max(3, loc_ring)
        return loc_ring

    def allow_money(self):
        return True

    def set_vanilla(self):
        if self._vanilla is None:
            self._vanilla = self.item
        else:
            assert self._vanilla == self.item

    @property
    def item(self):
        return Item(self._reward.m_ItemId[0], self._reward.m_ItemNum[0])

    @item.setter
    def item(self, value):
        assert self._vanilla == self.item

        if value.is_money:
            assert value.item_id == 0
            assert value.number > 0
            self._reward.m_RewardType[0] = 1000
        else:
            assert value.item_id > 0
            assert value.number < 100
            self._reward.m_RewardType[0] = 1001
        self._reward.m_ItemId[0] = value.item_id
        self._reward.m_ItemNum[0] = value.number

    @property
    def box_type(self):
        return BoxType(self._reward.m_BoxType)

    @property
    def is_chest(self):
        assert self.box_type is not BoxType.Black_Chest
        return self.box_type in [BoxType.Brown_Chest, BoxType.Red_Chest, BoxType.Blue_Chest, BoxType.Black_Chest,
                                 BoxType.Brown_Chest_Sea, BoxType.Red_Chest_Sea, BoxType.Blue_Chest_Sea]

    @property
    def is_blue_sparkle(self):
        return self.treasure_effect == TreasureEffect.Blue_Sparkle

    @property
    def is_green_sparkle(self):
        return self.treasure_effect == TreasureEffect.Green_Sparkle

    @property
    def is_ocean_sparkle(self):
        return self.treasure_effect == TreasureEffect.Ocean_Sparkle

    @property
    def treasure_effect(self):
        return TreasureEffect(self._reward.m_EffectId)

    def get_lines(self):
        assert self._map_data
        lines = []
        if self.box_type != BoxType.NONE:
            obj_type = self.box_type
        else:
            assert self.treasure_effect != TreasureEffect.NONE
            obj_type = self.treasure_effect

        seen = set()
        for md in self._map_data:
            curr = (md.region, md.location)
            if curr in seen:
                continue
            seen.add(curr)
            if DEBUG_PRINTOUTS:
                lines.append([md.region, md.location, obj_type.name, self._treasure.m_id, '',
                              self._vanilla.item_id, self._vanilla.get_name(), self._vanilla.item_type.name,
                              self.item.item_id, self.item.get_name(), self.item.item_type.name])
            else:
                lines.append([md.region, md.location, obj_type.name.replace('_', ' '),
                              self._vanilla.get_name(), self.item.get_name()])
        return lines


class SlotItemNpc(SlotItem):
    def __init__(self, npcs, map_data, is_animal=False, is_missable=False):
        super().__init__(map_data, is_animal, is_missable)
        self._npcs = npcs


class SlotItemInquire(SlotItemNpc):
    # This could also be influenced by hear success rate.
    @property
    def ring(self):
        return super().ring

    def allow_money(self):
        return False

    def only_single(self):
        return True

    @property
    def item(self):
        for npc in self._npcs:
            if npc.m_PossessionInfo > 0:
                return Item(npc.m_PossessionInfo, 1)
        raise Exception("No possession info found")

    @item.setter
    def item(self, value):
        assert self._vanilla == self.item
        assert not value.is_money
        assert value.number == 1

        base_success, inf_rank = calc_base_inf(self.ring, value)

        for npc in self._npcs:
            assert npc.m_PossessionInfo > 0
            npc.m_PossessionInfo = value.item_id
            npc.m_HearBaseRate = base_success
            npc.m_InfRank = inf_rank

    def get_lines(self):
        lines = []
        gametext = Mod.load_table('GameText/Localize/EN-US/SystemText/GameTextFC')
        seen = set()
        for npc, md in zip(self._npcs, self._map_data):
            dlg = npc.m_NameForDlg
            name = gametext.get_row(dlg).m_gametext[0]
            curr = (md.region, md.location, name)
            if curr in seen:
                continue
            seen.add(curr)
            if DEBUG_PRINTOUTS:
                lines.append([md.region, md.location, name, npc.m_id, npc.m_UniqueID, npc.m_CharaID, 'Inquire',
                              self._vanilla.item_id, self._vanilla.get_name(), self._vanilla.item_type.name,
                              self.item.item_id, self.item.get_name(), self.item.item_type.name])
            else:
                lines.append([md.region, md.location, name, 'Inquire',
                              self._vanilla.get_name(), self.item.get_name()])
        return lines


class SlotItemCollection(SlotItemNpc):
    # npcs only include for spoiler log info
    def __init__(self, npcs, treasure, map_data, is_animal):
        super().__init__(npcs, map_data, is_animal)
        self._treasure = treasure
        treasure.set_from_collection()

    def allow_money(self):
        return True

    def set_vanilla(self):
        super().set_vanilla()
        assert self._treasure
        self._treasure.set_vanilla()

    @property
    def item(self):
        assert self._treasure
        return self._treasure.item

    @item.setter
    def item(self, value):
        assert self._vanilla == self.item
        assert self._treasure

        base_success, inf_rank = calc_base_inf(self.ring, value)

        for npc in self._npcs:
            npc.m_HearBaseRate = base_success
            npc.m_InfRank = inf_rank
            npc.m_HearRiseRate = 50

        self._treasure.item = value

    def get_lines(self):
        lines = []
        gametext = Mod.load_table('GameText/Localize/EN-US/SystemText/GameTextFC')
        seen = set()
        for npc, md in zip(self._npcs, self._map_data):
            dlg = npc.m_NameForDlg
            name = gametext.get_row(dlg).m_gametext[0]
            curr = (md.region, md.location, name)
            if curr in seen:
                continue
            seen.add(curr)
            if DEBUG_PRINTOUTS:
                lines.append([md.region, md.location, name, npc.m_id, npc.m_UniqueID, npc.m_CharaID, 'Collection',
                              self._vanilla.item_id, self._vanilla.get_name(), self._vanilla.item_type.name,
                              self.item.item_id, self.item.get_name(), self.item.item_type.name])
            else:
                lines.append([md.region, md.location, name, 'Collection',
                              self._vanilla.get_name(), self.item.get_name()])

        return lines

class Item:
    def __init__(self, item_id, number):
        self._item_id = item_id
        self._number = number

    @property
    def is_crested_key(self):
        if self.item_type != ItemType.VALUABLES:
            return False
        name = self.get_name()
        return name == 'Crested Key'

    @property
    def is_letter_fragment(self):
        if self.item_type != ItemType.VALUABLES:
            return False
        name = self.get_name()
        return name == 'Letter Fragment'

    @property
    def is_seed(self):
        if self.item_type != ItemType.VALUABLES:
            return False
        name = self.get_name()
        return 'Seed' in name or name == 'Embershroom Bed'

    @property
    def is_livestock(self):
        if self.item_type != ItemType.VALUABLES:
            return False
        name = self.get_name()
        return name in ['Cow', 'Pig', 'Sheep']

    @property
    def is_trade_goods(self):
        if self.item_type != ItemType.INFORMATION:
            return False
        name = self.get_name()
        return 'Trade Goods' in name

    @property
    def is_blueprint(self):
        if self.item_type != ItemType.INFORMATION:
            return False
        name = self.get_name()
        return 'Blueprint' in name

    @property
    def is_material(self):
        return self.item_type == ItemType.MATERIAL

    @property
    def is_recipe(self):
        if self.item_type != ItemType.INFORMATION:
            return False
        name = self.get_name()
        return 'Recipe' in name and 'Smithy' not in name

    @property
    def is_information(self):
        if self.item_type != ItemType.VALUABLES:
            return False
        name = self.get_name()
        return name.endswith('Information')

    @property
    def is_music_score(self):
        if self.item_type != ItemType.VALUABLES:
            return False
        name = self.get_name()
        return 'Music Score' in name

    @property
    def is_weapon(self):
        return self.item_type.value < ItemType.HEAD.value and self.item_type != ItemType.NONE

    @property
    def is_armor(self):
        return self.item_type in [ItemType.HEAD, ItemType.BODY, ItemType.SHIELD, ItemType.ACCESSORY]

    @property
    def is_accessory(self):
        return self.item_type == ItemType.ACCESSORY

    @property
    def is_equipment(self):
        return self.is_weapon or self.is_armor or self.is_accessory

    @property
    def is_healing(self):
        return self.item_type in [ItemType.ITEM_HP, ItemType.ITEM_SP, ItemType.ITEM_RESURRECTION]

    @property
    def is_stat_up(self):
        return self.item_type == ItemType.STATUS_UP

    @property
    def is_rune(self):
        return self.item_type == ItemType.RUNES

    @property
    def is_food(self):
        return self.item_type in [ItemType.FOOD_ITEM, ItemType.FOOD_MEAT, ItemType.FOOD_FISH,
                                  ItemType.FOOD_GRAIN, ItemType.FOOD_VEGETABLES, ItemType.FOOD_SOUP,
                                  ItemType.FOOD_OTHERS, ItemType.FOOD_MATERIAL]

    @property
    def is_sell_only(self):
        return self.item_type == ItemType.ITEM_SALE

    @property
    def is_battle(self):
        return self.item_type == ItemType.BATTLE_ITEM

    @property
    def is_nut(self):
        if self.item_type == ItemType.STATUS_UP:
            assert "Nut" in self.get_name()
        return self.item_type == ItemType.STATUS_UP

    @property
    def is_misc(self):
        return self.is_money or self.item_type in [
            ItemType.ITEM_HP,
            ItemType.ITEM_SP,
            ItemType.ITEM_RESURRECTION,
            ItemType.BATTLE_ITEM # soulstones, bottles, herbs, pomegranates, ....
        ]

    @property
    def is_money(self):
        if self._item_id == 0:
            assert self._number > 0
            return True
        assert self._number < 100
        return False

    @property
    def item_type(self):
        items = get_item_data()
        return items[self._item_id].item_type

    @property
    def item_id(self):
        return self._item_id

    @property
    def number(self):
        return self._number

    def get_name(self):
        if self.is_money:
            return f'{self._number} leaves'
        items = get_item_data()
        assert self._item_id in items
        if self._number > 1:
            return f'{items[self._item_id].name} x{self._number}'
        return items[self._item_id].name

    def __eq__(self, other):
        return self._item_id == other._item_id \
            and self._number == other._number


class SlotItemNpcInventory(SlotItemNpc):
    @property
    def ring(self):
        max_friendship_lvl = 1
        for npc in self._npcs:
            if npc.m_ItemID[self._index] > 0:
                max_friendship_lvl = max(max_friendship_lvl, npc.m_FriendshipLv)

        r = super().ring
        if max_friendship_lvl == 2:
            r = max(r, 3)
        elif max_friendship_lvl == 3:
            r = max(r, 4)

        return r


class SlotItemEntreat(SlotItemNpcInventory):
    def __init__(self, npcs, index, map_data, is_animal, is_missable=False):
        super().__init__(npcs, map_data, is_animal, is_missable)
        self._index = index

    # Invalid if:
    # -- all item ids are 0
    # -- any nonzero item ids are different
    def is_valid(self):
        item_id = 0
        for npc in self._npcs:
            if item_id == 0:
                item_id = npc.m_ItemID[self._index]
            elif npc.m_ItemID[self._index] == 0:
                # Ok if the item is not always available.
                # Additional items sometime unlock later, for example.
                pass
            elif npc.m_ItemID[self._index] != item_id:
                # Expect all items to be in the same order across npcs
                import pudb
                pudb.set_trace()
                return False
        return item_id > 0

    # Could add dependence on location too
    @property
    def ring(self):
        loc_ring = super().ring
        if loc_ring == 0:
            return 0

        fame = 0
        for npc in self._npcs:
            if npc.m_ItemBaseRate[self._index] > 0:
                # large negative values increase to 100%
                # success % = (base + max(0, fame - inf) * rate) / 10
                f = (1000 - npc.m_ItemBaseRate[self._index]) // 50 + npc.m_ItemInfRank[self._index]
                fame = max(fame, f)

        if fame <= 15:
            return max(1, loc_ring)
        if fame <= 40:
            return max(2, loc_ring)
        return max(3, loc_ring)

    def allow_money(self):
        return False

    @property
    def item(self):
        for npc in self._npcs:
            if npc.m_ItemID[self._index]:
                break
        else:
            raise Exception("No item found in set of npcs")
        return Item(npc.m_ItemID[self._index], npc.m_ItemNum[self._index])

    @item.setter
    def item(self, value):
        assert self._vanilla == self.item
        assert not value.is_money, self.__class__
        assert value.item_id > 0
        assert value.number < 100

        base_success, fame_min = calc_base_inf(self.ring, value)

        for npc in self._npcs:
            if npc.m_ItemID[self._index]:
                npc.m_ItemID[self._index] = value.item_id
                npc.m_ItemNum[self._index] = value.number
                npc.m_ItemBaseRate[self._index] = base_success
                npc.m_ItemInfRank[self._index] = fame_min

    def get_lines(self, path_action='Entreat'):
        lines = []
        gametext = Mod.load_table('GameText/Localize/EN-US/SystemText/GameTextFC')
        seen = set()
        for npc, md in zip(self._npcs, self._map_data):
            dlg = npc.m_NameForDlg
            name = gametext.get_row(dlg).m_gametext[0]
            curr = (md.region, md.location, name)
            if curr in seen:
                continue
            seen.add(curr)
            if DEBUG_PRINTOUTS:
                lines.append([md.region, md.location, name, npc.m_id, npc.m_UniqueID, npc.m_CharaID, path_action,
                              self._vanilla.item_id, self._vanilla.get_name(), self._vanilla.item_type.name,
                              self.item.item_id, self.item.get_name(), self.item.item_type.name])
            else:
                lines.append([md.region, md.location, name, path_action,
                              self._vanilla.get_name(), self.item.get_name()])

        return lines


class SlotItemPurchase(SlotItemEntreat):
    @property
    def cost(self):
        c = 0
        for npc in self._npcs:
            if c == 0:
                c = npc.m_ItemPrice[self._index]
            elif npc.m_ItemPrice[self._index]:
                assert c == npc.m_ItemPrice[self._index]
        return c

    # TODO: does haggle price need to be set too?
    def _set_cost(self, value):
        for npc in self._npcs:
            if npc.m_ItemPrice[self._index]:
                npc.m_ItemPrice[self._index] = value
                discount = random.sample(range(3, 8), 1)[0]
                npc.m_ItemDiscountPrice[self._index] = value * discount // 10

    @property
    def ring(self):
        loc_ring = super(SlotItemEntreat, self).ring
        if loc_ring == 0:
            return 0
        # These costs are pretty arbitrary, tune as needed
        if self.cost >= 20000:
            return max(3, loc_ring)
        if self.cost >= 6000:
            return max(2, loc_ring)
        return loc_ring

    # Pick an item that is of reasonable price
    def is_candidate(self, item, ring, *callbacks):
        if not super().is_candidate(item, ring, *callbacks):
            return False

        item_buy_value = estimate_buy_value(item)
        slot_buy_value = estimate_buy_value(self.item)
        return slot_buy_value >= 0.5 * min(slot_buy_value, self.cost)

    @property
    def item(self):
        for npc in self._npcs:
            if npc.m_ItemID[self._index]:
                return Item(npc.m_ItemID[self._index], npc.m_ItemNum[self._index])
        raise Exception("Failed to find an item")

    @item.setter
    def item(self, value):
        assert self._vanilla == self.item
        assert not value.is_money, self.__class__
        assert value.item_id > 0
        assert value.number < 100

        base_success, inf_rank = calc_base_inf(self.ring, value)

        for npc in self._npcs:
            if npc.m_ItemID[self._index]:
                npc.m_ItemID[self._index] = value.item_id
                npc.m_ItemNum[self._index] = value.number
                npc.m_ItemBaseRate[self._index] = base_success
                npc.m_ItemInfRank[self._index] = inf_rank

        total = estimate_buy_value(value) * value.number
        new_cost = random.randint(int(total * 0.5), int(total * 1.2))

        if new_cost <= 100:
            new_cost = max(10, (new_cost // 10) * 10)
        elif new_cost <= 1000:
            new_cost = (new_cost // 100) * 100
        else:
            new_cost = (new_cost // 1000) * 1000

        self._set_cost(new_cost)

    def get_lines(self):
        return super().get_lines('Purchase')


class SlotItemContend(SlotItemEntreat):
    @property
    def ring(self):
        loc_ring = super(SlotItemEntreat, self).ring
        if loc_ring == 0:
            return 0

        lvl = 100
        for npc in self._npcs:
            if npc.m_RiskLv_Item > 0:
                lvl = min(lvl, npc.m_RiskLv_Item)

        if lvl <= 20:
            return max(1, loc_ring)
        if lvl <= 40:
            return max(2, loc_ring)
        return max(3, loc_ring)

    def get_lines(self):
        return super().get_lines('Contend')


class NPC:
    def __init__(self, unique_id, chara_id):
        self._unique_id = unique_id
        self._chara_id = chara_id
        self._npc_rows = []
        self._npc_map_data = []
        self._treasure = None
        self._is_animal = False

    def merge(self, other):
        self._npc_rows += other._npc_rows
        self._npc_map_data += other._npc_map_data
        # Not tested or needed for any other cases
        assert self._unique_id != other._unique_id
        assert self._treasure is None
        assert self._is_animal is False

    # animal comes from flags in map data
    @property
    def is_animal(self):
        return self._is_animal

    @is_animal.setter
    def is_animal(self, value):
        if value and not self._is_animal:
            self._is_animal = True

    def add_treasure(self, treasure):
        assert self._treasure is None
        self._treasure = treasure
        self._treasure.set_from_collection()

    def is_active(self):
        return len(self._npc_rows) > 0

    def add_row(self, row, map_data):
        assert row.m_UniqueID == self._unique_id
        assert row.m_CharaID == self._chara_id
        # TODO: many duplicates, instead try a dict to link rows and maps
        self._npc_rows.append(row)
        self._npc_map_data.append(map_data)

    def build_slots_collection(self):
        # Likely no map spawns the treasure for some reason...
        if self._treasure is None:
            return []
        if not self._treasure._map_data:
            return []

        # Lutus
        if self._npc_rows[0].m_PossessionInfo == 210047:
            # Lutus has 2 cases, 1 just in Wishvale, and the
            # other in both Wishvale (Prologue) and Cragspear.
            # Only allow the later to prevent 2 separate slots
            # for the same treasure.
            if self._npc_map_data[0].location == 'Wishvale':
                return []

        # Confirm no conflicts between information
        pinfo = 0
        for i, npc in enumerate(self._npc_rows):
            if pinfo == 0:
                pinfo = npc.m_PossessionInfo
            elif npc.m_PossessionInfo > 0:
                assert npc.m_PossessionInfo == pinfo

        items = get_item_data()
        assert items[pinfo].name == 'Collection Point Info'

        return [SlotItemCollection(self._npc_rows, self._treasure, self._npc_map_data, self.is_animal)]

    def build_slots_information(self):
        # Confirm no conflicts between information
        pinfo = 0
        for npc in self._npc_rows:
            if pinfo == 0:
                pinfo = npc.m_PossessionInfo
            elif npc.m_PossessionInfo > 0:
                assert pinfo == npc.m_PossessionInfo

        if pinfo == 0:
            return []

        items = get_item_data()
        if items[pinfo].name == 'Collection Point Info':
            return []

        return [SlotItemInquire(self._npc_rows, self._npc_map_data, self.is_animal)]

    def build_slots_for_items(self):
        for npc in self._npc_rows:
            has_items = any(map(lambda x: x > 0, npc.m_ItemID))
            if has_items:
                break
        else:
            return []

        path_action = None
        if npc.m_id in npcs_path_actions:
            path_action = npcs_path_actions[npc.m_id]
        else:
            for npc in self._npc_rows:
                has_items = any(map(lambda x: x > 0, npc.m_ItemID))
                has_price = any(map(lambda x: x > 0, npc.m_ItemPrice))
                has_enemy = npc.m_Item_EnemyGroupID > 0
                has_lvl = npc.m_RiskLv_Item > 0 and npc.m_RiskLv_Item < 100
                if has_enemy and has_lvl:
                    if path_action:
                        assert path_action == PathAction.CONTEND
                    else:
                        path_action = PathAction.CONTEND
                elif has_price:
                    if path_action:
                        assert path_action == PathAction.PURCHASE
                    else:
                        path_action = PathAction.PURCHASE
                elif has_items:
                    if path_action:
                        assert path_action == PathAction.ENTREAT
                    else:
                        path_action = PathAction.ENTREAT

        if path_action == PathAction.CONTEND:
            slot_class = SlotItemContend
        elif path_action == PathAction.PURCHASE:
            slot_class = SlotItemPurchase
        elif path_action == PathAction.ENTREAT:
            slot_class = SlotItemEntreat
        else:
            import pudb
            pudb.set_trace()
            sys.exit()

        missable = False
        for npc in self._npc_rows:
            if npc.m_id in missable_slots:
                missable = True
                break

        slots = []
        for i in range(5):
            slot = slot_class(self._npc_rows, i, self._npc_map_data, self.is_animal, missable)
            if slot.is_valid():
                slots.append(slot)

        return slots


class BoxType(Enum):
    NONE = 0
    Brown_Chest = 1
    Red_Chest = 2
    Black_Chest = 3
    Sheep4 = 4
    Sheep5 = 5
    Llama = 6
    Blue_Chest = 7
    Brown_Chest_Sea = 8
    Red_Chest_Sea = 9
    Blue_Chest_Sea = 10

class TreasureEffect(Enum):
    NONE = 0
    Blue_Sparkle = 1176
    Green_Sparkle = 2514 # materials, reappear after X battles
    Ocean_Sparkle = 2600

class MapObj(Enum):
    NONE                 = 0
    NPC                  = 1
    TREASURE             = 6
    VILLAGE_EDIT         = 18
    LINER                = 25
    MATERIALS            = 27
    TUTORIAL             = 51
    FARM                 = 53
    RANCH                = 54
    ANIMAL               = 55
    Guide                = 56
    VILLAGE_EDIT_TALK    = 59
