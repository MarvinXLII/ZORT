from enum import Enum
import glob
from pathlib import Path
import csv
import sys
from dataclasses import dataclass
from utility import get_filename

from typing import List

sys.path.append('src')
from pak import Mod

Mod.set_rootdir('../Octopath_Traveler0')
Mod.initialize()


items = dict()
chests = dict()
maps = dict()


def to_csv(data, filename):
    first = next(outdata.values())
    output = open(filename, 'w')
    csvwriter = csv.writer(output)
    headers = list(first.__dataclass_fields__.keys())
    csvwriter.writerow(headers)
    for key, obj in data.items():
        lst = list(str(getattr(obj, x)) for x in obj.__dataclass_fields__.keys())
        csvwriter.writerow(lst)
    output.close()
    

@dataclass
class Chest:
    mid: int
    obj: str
    item: str
    map_id: List[int] # MapData keys


@dataclass
class MapData:
    mid: int
    region: str
    location: str
    ring: int
    label: str

    def __str__(self):
        return f'{self.region}: {self.location}'

    def __hash__(self):
        return hash(str(self))


def get_map_data():
    if maps:
        return maps
    
    gametext_map = Mod.load_table('GameText/Localize/EN-US/SystemText/GameTextMap')
    map_list = Mod.load_table('Map/MapListTable')

    map_to_rings = dict()
    with open(get_filename('csv/map_rings.csv'), 'r') as file:
        reader = csv.reader(file)
        header = next(reader, None)
        assert header[0] == 'm_id'
        assert header[1] == 'ring'
        for row in reader:
            map_to_rings[int(row[0])] = int(row[1])

    def get_map(map_row):
        try:
            region = gametext_map.get_row(map_row.m_RegionText).m_gametext[0]
        except:
            region = f'NO REGION {map_row.m_RegionText}'
        try:
            name = gametext_map.get_row(map_row.m_MapText).m_gametext[0]
        except:
            name = f'NO NAME {map_row.m_MapText}'
        assert map_row.m_id in map_to_rings
        return MapData(map_row.m_id, region, name, map_to_rings[map_row.m_id], map_row.m_MapLabel)

    for row in map_list.iter_rows():
        maps[row.m_id] = get_map(row)

    maps[900001].location = 'Wishvale (Prologue)'
    maps[900003].location = 'Wishvale (Prologue)'
    return maps



def get_collections():
    items = get_item_data()





# Link chest id to reward
def get_chest_data():
    if chests:
        return chests

    treasures = Mod.load_table('Object/TreasureBoxList')
    rewards = Mod.load_table('Object/TreasureBoxRewardList')
    gametext_item = Mod.load_table('GameText/Localize/EN-US/SystemText/GameTextItem')
    item_list = Mod.load_table('Item/ItemList')

    treasure_to_map = dict()
    filenames = glob.glob('../Octopath_Traveler0/Content/Local/DataBase/Npc/NpcSetList*.uasset')
    filenames.sort()
    for filename in filenames:
        filename = filename[:-7]
        filename = filename.split('../Octopath_Traveler0/Content/Local/DataBase/')[1]
        table = Mod.load_table(filename)
        for row in table.iter_rows():
            # 6: chest
            # 27: sparkle / collection / material
            if row.m_MapObjType in [6,27,53,54]:
                try:
                    assert row.m_TreasureBox > 0
                except:
                    print('ERROR', filename)
                if row.m_TreasureBox not in treasure_to_map:
                    treasure_to_map[row.m_TreasureBox] = []
                treasure_to_map[row.m_TreasureBox].append(row.m_MapID)

    def get_type(reward_id):
        reward = rewards.get_row(reward_id)
        effect = reward.m_EffectId
        box_type = reward.m_BoxType
        if effect == 0:
            assert box_type > 0
            if box_type == 1:
                return 'Brown Chest'
            elif box_type == 2:
                return 'Red Chest'
            elif box_type == 3:
                return 'Black Chest'
            elif box_type == 4:
                return 'Sheep (4)'
            elif box_type == 5:
                return 'Sheep (5)'
            elif box_type == 6:
                return 'Llama'
            elif box_type == 7:
                return 'Blue Chest'
            elif box_type == 8:
                return 'Floating Brown Chest'
            elif box_type == 9:
                return 'Floating Red Chest'
            elif box_type == 10:
                return 'Floating Blue Chest'
            else:
                sys.exit()
        if effect == 2514:
            return 'Material'
        if effect == 1176:
            return 'Sparkles'
        if effect == 2600:
            return 'TBD' # Material/Sparkles at sea (typically fish/squid food ingredients)
        print('ERROR: EFFECT NOT INCLUDED', effect)
        sys.exit()

    def get_item_name(item_id):
        try:
            row = item_list.get_row(item_id)
            return gametext_item.get_row(row.m_NameID).m_gametext[0]
        except:
            # import pudb
            # pudb.set_trace()
            return f'NO NAME {item_id}'

    def get_reward(reward_id):
        reward = rewards.get_row(reward_id)
        item_type = get_type(reward_id)
        if item_type in ['Material','Sparkles','TBD']:
            rw = []
            for i in range(0, 10):
                if reward.m_ItemId[i] == 0 and reward.m_ItemNum[i] == 0:
                    assert reward.m_RewardProbability[i] == 0
                    return '; '.join(rw)
                if reward.m_ItemId[i] == 0:
                    item = f'{reward.m_ItemNum[i]} leaves'
                else:
                    item = get_item_name(reward.m_ItemId[i])
                    if reward.m_ItemNum[i] > 1:
                        item = f'{item} x{reward.m_ItemNum[i]}'
                rw.append(item)

        if reward.m_RewardType[0] == 1000:
            assert reward.m_ItemId[0] == 0
            assert reward.m_ItemNum[0] > 0
            for i in range(1, 10):
                assert reward.m_ItemNum[i] == 0
            return f'{reward.m_ItemNum[0]} leaves'

        assert reward.m_RewardType[0] == 1001
        assert reward.m_ItemId[0] > 0
        for i in range(1, 9):
            assert reward.m_ItemId[i] == 0

        item = get_item_name(reward.m_ItemId[0])
        if reward.m_ItemNum[0] > 1:
            return f'{item} x{reward.m_ItemNum[0]}'

        return item

    for treasure in treasures.iter_rows():
        try:
            obj_type = get_type(treasure.m_Treasures[0])
        except:
            print(treasure.m_id, 'no object type; skipping')
            continue
        try:
            name = get_reward(treasure.m_Treasures[0])
        except:
            print(treasure.m_id, 'no reward; skipping')
            continue
        try:
            chests[treasure.m_id] = Chest(treasure.m_id, obj_type, name, treasure_to_map[treasure.m_id])
        except:
            print(treasure.m_id, 'not in treasure_to_map; skipping')

    return chests



class ItemType(Enum):
    NONE               = 0
    SWORD              = 1
    AXE                = 2
    DAGGER             = 3
    PAPERS             = 4
    ROD                = 5
    BOW                = 6
    LANCE              = 7
    FAN                = 8
    HEAD               = 9
    BODY               = 10
    ACCESSORY          = 11 # NECK
    ITEM_HP            = 12
    ITEM_SP            = 13
    ITEM_RESURRECTION  = 14
    SHIELD             = 15
    RUNES              = 16
    VALUABLES          = 17
    INFORMATION        = 18
    MATERIAL           = 19
    EXP                = 20
    LEVEL              = 21
    RESOURCE           = 22
    STATUS_UP          = 23
    BATTLE_ITEM        = 24
    FOOD_ITEM          = 25
    SOUNDTEST          = 26
    ITEM_NOTE          = 27
    FOOD_MEAT          = 28
    FOOD_FISH          = 29
    FOOD_GRAIN         = 30
    FOOD_VEGETABLES    = 31
    FOOD_SOUP          = 32
    FOOD_OTHERS        = 33
    ITEM_SALE          = 34
    FOOD_MATERIAL      = 35
    

@dataclass
class Item:
    mid: int
    item_type: ItemType
    name: str
    buy: int
    sell: int

def get_item_data():
    if items:
        return items
    
    item_list = Mod.load_table('Item/ItemList')
    gametext_item = Mod.load_table('GameText/Localize/EN-US/SystemText/GameTextItem')

    # Enum Kingship.EITEM_TYPE
    def get_item_type(it):
        return ItemType(it)

    for row in item_list.iter_rows():
        try:
            name = gametext_item.get_row(row.m_NameID).m_gametext[0]
        except:
            name = ''
        it = get_item_type(row.m_TypeID)
        items[row.m_id] = Item(row.m_id, it, name, row.m_BuyValue, row.m_SellValue)

    return items


# if __name__ == '__main__':
#     maps = get_map_data()
#     chests = get_chest_data()

#     @dataclass
#     class Object:
#         mid: int
#         obj: str
#         item: str
#         locations: str
    
#     seen = set()
#     output = open('chests.csv', 'w')
#     csvwriter = csv.writer(output)
#     headers = list(Object.__dataclass_fields__.keys())
#     csvwriter.writerow(headers)
#     for key, chest in chests.items():
#         locations = [maps[k] for k in chest.map_id]
#         locations = '; '.join(map(str, locations))
#         obj = Object(chest.mid, chest.obj, chest.item, locations)
#         lst = list(str(getattr(obj, x)) for x in obj.__dataclass_fields__.keys())
#         csvwriter.writerow(lst)
#     output.close()
