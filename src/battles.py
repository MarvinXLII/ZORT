import sys

from pak import Mod


def scale_battles(settings):
    enemy = Mod.load_table('Enemy/EnemyID')

    for row in enemy.iter_rows():
        if row.m_id == 98021: continue # Watch Captain Fried (first battle)
        row.m_Exp = int(row.m_Exp * settings['battles_scale_exp'])
        row.m_JP = int(row.m_JP * settings['battles_scale_jp'])
        row.m_Money = int(row.m_Money * settings['battles_scale_leaves'])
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
