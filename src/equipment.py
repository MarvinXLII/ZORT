import random

from pak import Mod
from rando import Rando


class Item:
    def __init__(self, item_row):
        # gametext_item = Mod.load_table('GameText/Localize/EN-US/SystemText/GameTextItem')
        # try:    self.name = gametext_item.get_row(item_row.m_NameID).m_gametext[0]
        # except: self.name = ''
        self.item_id = item_row.m_id
        self.type_id = item_row.m_TypeID
        self.weapon_id = item_row.m_WeaponTypeID
        self.patk = item_row.m_Param[9]
        self.pdef = item_row.m_Param[10]
        self.matk = item_row.m_Param[11]
        self.mdef = item_row.m_Param[12]
        self.agi = item_row.m_Param[13]
        self.crt = item_row.m_Param[14]
        self.acc = item_row.m_Param[15]
        self.eva = item_row.m_Param[16]


class ItemList:
    items = {}

    @staticmethod
    def get_items():
        if not ItemList.items:
            item_list = Mod.load_table('Item/ItemList')
            for row in item_list.iter_rows():
                ItemList.items[row.m_id] = Item(row)
        return ItemList.items


# Could be way more efficient....
def get_similar_weapon(vanilla, weapon_type_id=None, n=2):
    if weapon_type_id == 0:
        return 0

    items = ItemList.get_items()

    v_item = items[vanilla]
    if weapon_type_id is None:
        weapon_type_id = v_item.type_id
    candidates = [item for item in items.values() if item.weapon_id == weapon_type_id and item.type_id <= 8]

    def calc_atk(item):
        if item.patk == 0:
            return item.matk
        elif item.matk == 0:
            return item.patk
        return (item.patk + item.matk) / 2

    v_atk = calc_atk(v_item)
    candidates.sort(key=lambda x: abs(calc_atk(x) - v_atk))
    cost = [abs(calc_atk(x) - v_atk) for x in candidates]
    for i, c in enumerate(candidates):
        diff = abs(calc_atk(c) - v_atk)
        if diff > 10:
            break
    n = max(n, i)
    r_item = random.sample(candidates[:n], 1)[0]
    return r_item.item_id


# Could be way more efficient....
def get_similar_armor(vanilla, n=2):
    if vanilla == 0:
        return 0

    items = ItemList.get_items()
    v_item = items[vanilla]
    candidates = [item for item in items.values() if item.type_id == v_item.type_id]

    def calc_def(item):
        if item.pdef == 0:
            return item.mdef
        elif item.mdef == 0:
            return item.pdef
        return (item.pdef + item.mdef) / 2

    v_def = calc_def(v_item)
    candidates.sort(key=lambda x: abs(calc_def(x) - v_def))
    cost = [abs(calc_def(x) - v_def) for x in candidates]
    for i, c in enumerate(candidates):
        diff = abs(calc_def(c) - v_def)
        if diff > 10:
            break
    n = max(n, i)
    r_item = random.sample(candidates[:n], 1)[0]
    return r_item.item_id
