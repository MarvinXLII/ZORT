import sys

from pak import Mod


def start_with_spurning_ribbon():
    items = Mod.load_table('Item/ItemList')
    spurning_ribbon = items.get_row(150105)
    spurning_ribbon.m_SellValue = 0

    players = Mod.load_table('Character/CharaPlayer')
    mc = players.get_row(909)
    mc.m_EquipDef[5] = spurning_ribbon.m_id


def early_fast_travel():
    world_map_list = Mod.load_table('Map/WorldMapList')
    for row in world_map_list.iter_rows():
        row.m_FastTravelAvailable = 2


def free_buildings():
    village = Mod.load_table('Village/VillageBuildingResourceRequire')
    for row in village.iter_rows():
        row.m_ItemNums = 0


def free_upgrades():
    village = Mod.load_table('Village/VillageGradeUpResourceRequire')
    for row in village.iter_rows():
        row.m_ItemNums = 0


def path_actions_inquire():
    npc = Mod.load_table('Character/CharaNpcList')
    for row in npc.iter_rows():
        if row.m_HearBaseRate != 0:
            row.m_HearBaseRate = 1000

        
def path_actions_entreat():
    npc = Mod.load_table('Character/CharaNpcList')
    for row in npc.iter_rows():
        for i in range(5):
            if row.m_ItemPrice[i] == 0:
                if row.m_ItemBaseRate[i] != 0:
                    row.m_ItemBaseRate[i] = 1000

        
def path_actions_haggle():
    npc = Mod.load_table('Character/CharaNpcList')
    for row in npc.iter_rows():
        for i in range(5):
            if row.m_ItemPrice[i] != 0:
                if row.m_ItemDiscountPrice[i] != 0:
                    row.m_ItemBaseRate[i] = 1000


# What happens if price is set to 0?
def path_actions_purchase():
    npc = Mod.load_table('Character/CharaNpcList')
    for row in npc.iter_rows():
        for i in range(5):
            if row.m_ItemPrice[i] != 0:
                row.m_ItemPrice[i] = 1
                if row.m_ItemDiscountPrice[i] != 0:
                    row.m_ItemDiscountPrice[i] = 1

        
def path_actions_hire():
    npc = Mod.load_table('Character/CharaNpcList')
    for row in npc.iter_rows():
        if row.m_EmployPrice != 0:
            row.m_EmployPrice = 1
            if row.m_EmployDiscountPrice != 0:
                row.m_EmployDiscountPrice = 1


def path_actions_recruit():
    npc = Mod.load_table('Character/CharaNpcList')
    for row in npc.iter_rows():
        if row.m_EmployPrice == 0:
            if row.m_EmployBaseRate != 0:
                row.m_EmployBaseRate = 1000


# For now just rate; TODO remove items requirement
def path_actions_invite():
    npc = Mod.load_table('Character/CharaNpcList')
    for row in npc.iter_rows():
        if row.m_VillageInviteBaseRate != 0:
            row.m_VillageInviteBaseRate = 1000


# CON: Doesn't address in battle tutorials
# CON: Stops moving when you run into the tutorial's hit box
# PRO: This approach keeps WPF boosts from recruitment tutorials
def remove_tutorials():
    event_list = Mod.load_table('Event/EventList')
    for row in event_list.iter_rows():
        if 'EvTutorial' in row.m_Name:
            filename = f'Event/V{row.m_Version}/{row.m_Name}'
            tut = Mod.load_table(filename)
            for line in tut.iter_rows():
                if line.m_Command == 7100:
                    tut.del_row(line.m_id)
                    print('Deleting', filename, 'line', line.m_id)
