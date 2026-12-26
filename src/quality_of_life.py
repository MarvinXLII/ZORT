import sys

from pak import Mod


def start_with_spurning_ribbon():
    items = Mod.load_table('Item/ItemList')
    spurning_ribbon = items.get_row(150105)
    spurning_ribbon.m_SellValue = 0

    players = Mod.load_table('Character/CharaPlayer')
    mc = players.get_row(909)
    mc.m_EquipDef[5] = spurning_ribbon.m_id


# def early_fast_travel():
#     world_map_list = Mod.load_table('Map/WorldMapList')
#     for row in world_map_list.iter_rows():
#         row.m_FastTravelAvailable = 2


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


def quick_wishvale():

    table = Mod.load_table('Npc/NpcSetList_TP_Other_N0_9002_A1')
    row = table.get_row(94008)
    row.m_TrigConditionID[0] = 991125

    quests = Mod.load_table('Quest/QuestTrigCondition')

    def mod(m_id, vanilla, idx=0, val=0):
        row = quests.get_row(m_id)
        assert row.m_IntParam[idx] == vanilla, row.m_IntParam[idx]
        row.m_IntParam[idx] = val

    """
    Yield 2 from farm flag 991126 also triggers cutscene
    Set cutscene to a different trigger
    Comment out plant 2 seeds to prevent the new trigger from being set early
    Comment out raise 2 animals for consistency with plant 2 seeds

    NB: raising cow was set to raising a chicken, since chickens are given to you
    and I require raising 2 animals
    The player could raise other animals they have collected
    BEST just to set this flag to the same as growing 7 crops
    """

    # mod(991125, 2, 0) # plant 2 seeds
    mod(991126, 2, 0) # yield 2 from farm
    mod(991950, 7, 0) # grow 7 types of crops

    # mod(991376, 2, 0) # raise 2 animals
    mod(991377, 2, 0) # yield 2 from ranch
    # mod(991949, 102, 0, val=101) # raise a cow (can this be set to a chicken?)

    mod(991031, 1, 0) # Cook 1 meal

    mod(991407, 20, 0) # 20 decorations
    mod(991408, 25, 0) # 25 decorations
    mod(991409, 35, 0) # 35 decorations
    mod(991411, 45, 0) # 45 decorations

    mod(991180, 5, 0) # 5 invitations to wishvale
    mod(991458, 15, 0) # 15 invitations to wishvale
    mod(991459, 20, 0) # 20 invitations to wishvale
    mod(991460, 25, 0) # 25 invitations to wishvale
    mod(991462, 35, 0) # 35 invitations to wishvale

    mod(991401, 10, 1) # build 10 facilities
    mod(991402, 12, 1) # build 12 facilities
    mod(992062, 7, 0) # build all facilities

    mod(991452, 1, 0) # buy 1 trade good
    mod(991453, 3, 0) # 3 trade good lists

    # Build houses
    mod(991268, 2, 1)
    mod(991883, 3, 1)

    levels = Mod.load_table('Village/VillageTownLevelCondition')
    crops = levels.get_row(40063)
    assert crops.m_Condition == 991950
    cow = levels.get_row(40066)
    assert cow.m_Condition == 991949
    cow.m_Condition = crops.m_Condition

    # Item requirements - Give Stia 3 Quality Stones to build the Church
    ## NB: While this will cost 1 Healing Grape instead
    # of 3 Quality Stones, it still requires Quality to be present!
    # stia = task_list.get_row(90180)
    # assert stia.m_TaskItemId[0] == 130097 # Quality Stone
    # assert stia.m_TaskItemNum[0] == -3
    # stia.m_TaskItemId[0] = 51904
    # stia.m_TaskItemNum[0] = -1

    village = Mod.load_table('Village/VillageBuildingInitialData')
    counts = dict()
    for i, row in enumerate(village.iter_rows()):
        if row.m_DataId not in counts:
            counts[row.m_DataId] = 0
        counts[row.m_DataId] += 1

    data = [(k, v) for k, v in counts.items()]
    data.sort(key=lambda x: -x[1])

    def delete_obj(k):
        for row in village.iter_rows():
            if row.m_DataId == k:
                row.m_X = 0
                row.m_Y = 0

    for i, d in enumerate(data):
        if i == 26: continue # Fields
        if i == 28: continue # Messes with church (closer on screen and partly underground)
        if i == 35: continue # First lumber x4 (needed to build the workshop)
        delete_obj(d[0])


# TODO: update fast travel for Cerulean Caves (minor issue since no crashes there,
# can easily just warp out)
def early_fast_travel():
    table = Mod.load_table('Quest/LimitConditions')
    row = table.get_row(74)
    assert row.m_LimitType[0] == 30
    assert row.m_TrigConditionID[0] == 991313
    row.m_TrigConditionID[0] = 0

    # Crashes when fast traveling to Emberglow Slopes during chapters taking place there.
    # Force fast travel to take player to Emberglow: East District instead.
    world_map_list = Mod.load_table('Map/WorldMapList')
    emberglow_slopes = world_map_list.get_row(63)
    assert emberglow_slopes.m_FastTravelMap == 119
    assert emberglow_slopes.m_BelongingMap[0] == 119
    assert emberglow_slopes.m_BelongingMap[1] == 122
    assert all(map(lambda x: x == 0, emberglow_slopes.m_BelongingMap[2:]))
    emberglow_slopes.m_FastTravelMap = 57
    emberglow_slopes.m_BelongingMap[0] = 57
    emberglow_slopes.m_BelongingMap[1] = 119
    emberglow_slopes.m_BelongingMap[2] = 122
    emberglow_slopes.m_FastTravelDir = 3 # East

def early_world_map_chests():
    table = Mod.load_table('Quest/LimitConditions')
    row = table.get_row(75)
    assert row.m_LimitType[0] == 31
    assert row.m_TrigConditionID[0] == 991314
    row.m_TrigConditionID[0] = 0


def early_talk_to_animals():
    # Doing Path Actions on animals seems to stop midgame, but can be
    # fixed by officially unlocking it in the game, when available.
    # Keep code for now.
    #
    # TODO: Explore scripts unlocking this feature and see what else
    # gets set/reset
    # raise Exception()

    table = Mod.load_table('Quest/LimitConditions')
    row = table.get_row(76)
    assert row.m_LimitType[0] == 32
    assert row.m_TrigConditionID[0] == 991315
    row.m_TrigConditionID[0] = 0

    # filenames = [
    #     'Npc/NpcSetList_TP_Plain_N0_2001_A1',
    #     'Npc/NpcSetList_DP_Sea_N0_9001_C1',
    #     'Npc/NpcSetList_TP_Plain_N0_1001_C1',
    #     'Npc/NpcSetList_TP_Desert_N0_2001_A1',
    #     'Npc/NpcSetList_TP_Forest_N0_1001_B1',
    #     'Npc/NpcSetList_TP_HellMount_N0_2001_B1',
    #     'Npc/NpcSetList_TP_River_N0_2001_A1',
    #     'Npc/NpcSetList_TP_Desert_N0_1001_A1',
    #     'Npc/NpcSetList_TP_Plain_N0_2001_B1',
    #     'Npc/NpcSetList_TP_Sea_N0_1001_A1',
    #     'Npc/NpcSetList_FP_Forest_N0_9001_A1',
    #     'Npc/NpcSetList_DP_Sea_N0_9001_B1',
    #     'Npc/NpcSetList_TP_Sea_N0_2001_B1',
    #     'Npc/NpcSetList_TP_Mount_N0_2001_A1',
    #     'Npc/NpcSetList_DP_Sea_N0_9001_F1',
    #     'Npc/NpcSetList_TP_Mount_N0_1002_A1',
    #     'Npc/NpcSetList_TP_River_N0_1001_A1',
    #     'Npc/NpcSetList_TP_Sea_N0_2002_A1',
    #     'Npc/NpcSetList_TP_Snow_N0_2002_B1',
    #     'Npc/NpcSetList_TP_Snow_N0_1001_A1',
    #     'Npc/NpcSetList_TP_Snow_N0_2001_A1',
    #     'Npc/NpcSetList_FP_Cliff_N0_1002_A1',
    #     'Npc/NpcSetList_TP_Sea_N0_2001_A1',
    # ]

    # for filename in filenames:
    #     table = Mod.load_table(filename)
    #     for row in table.iter_rows():
    #         for j in range(4):
    #             if row.m_NoneConditionID[j] == 991315:
    #                 for i in range(4):
    #                     if row.m_TrigConditionID[i] == 0:
    #                         row.m_TrigConditionID[i] = 991315
    #                         break
    #                 else:
    #                     import pudb
    #                     pudb.set_trace()
    #                     sys.exit()
    #             elif row.m_TrigConditionID[j] == 991315:
    #                 row.m_TrigConditionID[j] = 0
    #                 break

    # ## NOT SURE WHAT THIS DOES
    # quest_list = Mod.load_table('Quest/QuestList')
    # row = quest_list.get_row(9001059)
    # assert row.m_QuestListViewCondition[1] == 991315
    # row.m_QuestListViewCondition[1] = 0

    # ## NOT SURE WHAT THIS DOES
    # quest_task_list = Mod.load_table('Quest/QuestTaskList')
    # row = quest_list.get_row(90569)
    # assert row.m_OpenConditionID[0] == 991315
    # row.m_OpenConditionID[0] = 0


def early_blue_treasure_box_open():
    table = Mod.load_table('Quest/LimitConditions')
    row = table.get_row(82)
    assert row.m_LimitType[0] == 36
    assert row.m_TrigConditionID[0] == 991474
    row.m_TrigConditionID[0] = 0


# Best to omit this since it could be a little confusing for the player.
# Quick Wishvale option should help accelerate early party member edit
# anyway.
def early_party_member_edit():
    table = Mod.load_table('Quest/LimitConditions')
    row = table.get_row(45)
    assert row.m_LimitType[0] == 11
    assert row.m_TrigConditionID[0] == 0
    assert row.m_NoneConditionID[0] == 991798
    # Unlocks this option as soon as you get Stia after building the Workshop,
    # but disappears right after you load a new screen!?
    # POSSIBLY an issue with EQUEST_CONDITION
    # 166 for default flag, but 153 for new flag
    row.m_NoneConditionID[0] = 991307

    # This does seem to fix it, but causes town level condition
    # to automatically progress through the next few levels
    # (techincally setting this flag a bit early).
    # The green target on Stia seems to stay (though leaving Wishvale again
    # was not tested).
    # Still, I'm hesitant to include this as is since it would be a bit
    # confusing for the player.
    table = Mod.load_table('Quest/QuestTrigCondition')
    row = table.get_row(991307)
    assert row.m_ConditionID == 153
    row.m_ConditionID = 166
