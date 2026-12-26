import sys

from pak import Mod


def _scale_enemy_stats_minval(row, settings, minval):
    assert row.m_MaxHP >= 8
    row.m_MaxHP = max(8, int(row.m_MaxHP * min(minval, settings['battles_scale_enemy_hp'])))
    row.m_AtkP = int(row.m_AtkP * min(minval, settings['battles_scale_enemy_phys_atk']))
    row.m_DefP = int(row.m_DefP * min(minval, settings['battles_scale_enemy_phys_def']))
    row.m_AtkM = int(row.m_AtkM * min(minval, settings['battles_scale_enemy_elem_atk']))
    row.m_DefM = int(row.m_DefM * min(minval, settings['battles_scale_enemy_elem_def']))
    row.m_Crt = int(row.m_Crt * min(minval, settings['battles_scale_enemy_crit']))
    # row.m_CrtDef = int(row.m_CrtDef * min(minval, settings['battles_scale_enemy_crit_def']))
    row.m_Hit = int(row.m_Hit * min(minval, settings['battles_scale_enemy_accuracy']))
    row.m_Avd = int(row.m_Avd * min(minval, settings['battles_scale_enemy_evasion']))
    row.m_Agi = int(row.m_Agi * min(minval, settings['battles_scale_enemy_speed']))


def scale_battles(settings):
    enemy = Mod.load_table('Enemy/EnemyID')

    cap = set([
        ## PROLOGUE MANDATORY BATTLES
        98021, # Watch Captain Fried
        98002, # Emerald Direwolf
        98008, # Scarlet Wings (MC solo battle)
        98020, # Scarlet Wings Corporal
        98030, # Scarlet Wings

        ## FOREST RANDOM ENCOUNTERS (PROLOGUE & MAIN GAME)
        32334, # Scaled Viper
        32343, # Marmot
        32344, # Shambling Weed

        ## CERULEAN CAVERNS (PROLOGUE & MAIN GAME)
        32393, # White Bat
        32345, # Wolf
        32347, # Howler

        ## Recruit Olberic mandatory battle
        98800, # Imposter Olberic
    ])

    nerf = set([
        # Mandatory battles as Sazantos, not always possible
        # if his weapons and/or skills get shuffled
        98040, # Cardinal
        99128, # Cardinal
        99129, # Cardinal
        98041, # Cardinal Teragraf
    ])

    do_nerf = settings['shuffle_skills'] or settings['shuffle_support'] \
        or settings['shuffle_job_weapons']

    for row in enemy.iter_rows():
        row.m_Exp = int(row.m_Exp * settings['battles_scale_exp'])
        row.m_JP = int(row.m_JP * settings['battles_scale_jp'])
        row.m_Money = int(row.m_Money * settings['battles_scale_leaves'])
        if row.m_id in cap:
            _scale_enemy_stats_minval(row, settings, 1)
        elif do_nerf and row.m_id in nerf:
            _scale_enemy_stats_minval(row, settings, 0.1)
        else:
            if settings['battles_scale_enemy_hp'] != 1:
                row.m_MaxHP = max(8, int(row.m_MaxHP * settings['battles_scale_enemy_hp']))
            row.m_AtkP = int(row.m_AtkP * settings['battles_scale_enemy_phys_atk'])
            row.m_DefP = int(row.m_DefP * settings['battles_scale_enemy_phys_def'])
            row.m_AtkM = int(row.m_AtkM * settings['battles_scale_enemy_elem_atk'])
            row.m_DefM = int(row.m_DefM * settings['battles_scale_enemy_elem_def'])
            row.m_Crt = int(row.m_Crt * settings['battles_scale_enemy_crit'])
            # row.m_CrtDef = int(row.m_CrtDef * settings['battles_scale_enemy_crit_def'])
            row.m_Hit = int(row.m_Hit * settings['battles_scale_enemy_accuracy'])
            row.m_Avd = int(row.m_Avd * settings['battles_scale_enemy_evasion'])
            row.m_Agi = int(row.m_Agi * settings['battles_scale_enemy_speed'])

    orgaldera = enemy.get_row(98031)
    orgaldera.m_MaxHP = max(100, orgaldera.m_MaxHP)
