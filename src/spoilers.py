from dataclasses import dataclass
import csv
import sys

from pak import Mod
from pathlib import Path
from weapons import WeaponType
from pc_stats import load_player_stats


def spoiler_recruits(recruits, path):
    if not recruits.replaced_by:
        return

    def write_line(slot):
        s = slot.rjust(20, ' ')
        print(s, ' <-- ', recruits.replaced_by[slot])

    filename = path / 'spoiler_recruits.txt'
    sys.stdout = open(filename, 'w', encoding='utf-8')

    write_line('Stia')
    write_line('Phenn')
    write_line('Ludo')
    write_line('Laurana')
    print('')
    write_line('Viator')
    write_line('Celsus')
    write_line('Macy')
    write_line('Alexia')
    write_line('Delitia')
    write_line('Saoirse')
    write_line('Sazantos')
    print('')
    write_line('Tressa')
    write_line('Therion')
    write_line('Alfyn')
    write_line('Primrose')
    write_line('Olberic')
    write_line("H'aanit")
    write_line('Ophilia')
    write_line('Cyrus')
    print('')
    write_line('Pius')
    write_line('El')
    write_line('Heidne')
    write_line('Goodwin')
    write_line('Carinda')
    write_line('Esperre')
    write_line('Xerc')
    write_line('Reime')
    write_line('Isla')
    print('')
    write_line('Richard')
    write_line('Bargello')
    write_line('Alaune')
    write_line('Tatloch')
    write_line('Rondo')
    write_line('Solon')
    write_line('Eltrix')

    sys.stdout.close()
    sys.stdout = sys.__stdout__



def spoiler_skills(skills, path):
    filename = path / 'spoiler_skills.txt'
    gametext_skill = Mod.load_table('GameText/Localize/EN-US/SystemText/GameTextSkill')
    skill_id = Mod.load_table('Skill/SkillID')
    gametext_pc = Mod.load_table('GameText/Localize/EN-US/SystemText/GameTextPC')
    gametext_char = Mod.load_table('GameText/Localize/EN-US/SystemText/GameTextCharacter')
    chara_player = Mod.load_table('Character/CharaPlayer')
    jobs = Mod.load_table('Character/JobID')

    ultimate_skills = Mod.load_table('Skill/SpecialSkillGrowthList')
    u_skill = {}
    for row in ultimate_skills.iter_rows():
        if row.m_SkillID == 0: continue
        if row.m_SpecialSkillID in u_skill: continue
        srow = skill_id.get_row(row.m_SkillID)
        u_skill[row.m_SpecialSkillID] = gametext_skill.get_row(srow.m_Name).m_gametext[0]

    def get_names(player):
        pc = chara_player.get_row(player.board.m_PlayerID)
        job = jobs.get_row(pc.m_JobID)
        pname = gametext_char.get_row(pc.m_Name).m_gametext[0]
        jname = gametext_pc.get_row(job.m_JobName).m_gametext[0]
        return pname, jname

    def get_weapon(weapon):
        wt = WeaponType(weapon)
        if wt == WeaponType.NONE:
            return ''
        return wt.name.capitalize()

    def get_skill(skill):
        row = skill_id.get_row(skill.sid)
        return gametext_skill.get_row(row.m_Name).m_gametext[0]

    def print_players(key, name=None, ultimate=True):
        pc = skills.players[key]
        if name is None:
            pname, jname = get_names(pc)
            print(f'  {pname}: {jname}')
        else:
            print('  ', name)
        print('')


        print('          Weapons:', get_weapon(pc.job.m_BaseWeapon))
        if weapon := get_weapon(pc.job.m_SubWeapon):
            print('                  ', weapon)
        print('')

        if pc.skills[0] != 0:
            print('           Battle:', get_skill(pc.skills[0]))
            for skill in pc.skills[1:]:
                if skill.sid == 0: break
                print('                  ', get_skill(skill))
            print('')

        if len(pc.support) > 0:
            if pc.support[0] != 0:
                print('          Support:', get_skill(pc.support[0]))
                for sup in pc.support[1:]:
                    if sup.sid == 0: break
                    print('                  ', get_skill(sup))
            print('')

        if ultimate:
            print('          Ultimate Technique:', u_skill[pc.board.m_PlayerID])
            print('')

    sys.stdout = open(filename, 'w', encoding='utf-8')

    print('==============')
    print('Main Character')
    print('==============')
    print('')
    print_players('MC_Prologue', name='Prologue', ultimate=False)
    print_players('MC_Warrior', name='Warrior', ultimate=False)
    print_players('MC_Merchant', name='Merchant', ultimate=False)
    print_players('MC_Thief', name='Thief', ultimate=False)
    print_players('MC_Apothecary', name='Apothecary', ultimate=False)
    print_players('MC_Hunter', name='Hunter', ultimate=False)
    print_players('MC_Cleric', name='Cleric', ultimate=False)
    print_players('MC_Scholar', name='Scholar', ultimate=False)
    print_players('MC_Dancer', name='Dancer', ultimate=False)
    print('')
    print('')
    print('   Ultimate Techniques:')
    print('')
    print('           ', u_skill[905], '/', u_skill[9005]) # Ring of Aelfric the Flamebringer (Prologue)
    print('           ', u_skill[906]) # Ring of Draefendi, The Huntress (Master of Wealth)
    print('           ', u_skill[901]) # Ring of Brand, the Thunderblade (Master of Power)
    print('           ', u_skill[903]) # Ring of Aeber, Prince of Thieves (Master of Fame)
    print('           ', u_skill[904]) # Ring of Alephan, the Scholarking (Master of All)
    print('           ', u_skill[907]) # Ring of Bifelgan, the Trader (Bestower of Wealth)
    print('           ', u_skill[908]) # Ring of Sealticge, Lady of Grace (Bestower of Power)
    print('           ', u_skill[902]) # Ring of Dohter, the Charitable (Bestower of Fame)
    print('')
    print('')
    print('===================')
    print('Playable Characters')
    print('===================')
    print('')

    print_players('Stia')
    print_players('Phenn')
    print_players('Ludo')
    print_players('Laurana')

    print_players('Viator')
    print_players('Celsus')
    print_players('Macy')
    print_players('Alexia')
    print_players('Delitia')
    print_players('Saoirse')
    print_players('Sazantos')

    print_players('Tressa')
    print_players('Therion')
    print_players('Alfyn')
    print_players('Primrose')
    print_players('Olberic')
    print_players("H'aanit")
    print_players('Ophilia')
    print_players('Cyrus')

    print_players('Pius')
    print_players('El')
    print_players('Heidne')
    print_players('Goodwin')
    print_players('Carinda')
    print_players('Esperre')
    print_players('Xerc')
    print_players('Reime')
    print_players('Isla')

    print_players('Richard')
    print_players('Bargello')
    print_players('Alaune')
    print_players('Tatloch')
    print_players('Rondo')
    print_players('Solon')
    print_players('Eltrix')

    sys.stdout.close()
    sys.stdout = sys.__stdout__


@dataclass
class Enemy:
    name: str
    shield: int
    HP: int
    SP: int
    AtkP: int
    DefP: int
    AtkM: int
    DefM: int
    AGI: int
    CRT: int
    CRTDef: int
    HIT: int
    AVD: int
    DamageRate: int
    Exp: int
    JP: int
    Money: int
    # pet_exp: int (always -1)
    StealLeaves: int
    StealItem: str

def spoiler_enemy_stats(path):
    enemies = Mod.load_table('Enemy/EnemyID')
    enemy_drop_id = Mod.load_table('Enemy/EnemyDropID')
    gametext = Mod.load_table('GameText/Localize/EN-US/SystemText/GameTextEnemy')
    gametext_item = Mod.load_table('GameText/Localize/EN-US/SystemText/GameTextItem')
    item_list = Mod.load_table('Item/ItemList')

    outfile = path / 'spoiler_enemy_stats.csv'
    output = open(outfile, 'w')
    csvwriter = csv.writer(output)

    headers = list(Enemy.__dataclass_fields__.keys())
    csvwriter.writerow(headers)
    for enemy in enemies.iter_rows():
        try:
            name = gametext.get_row(enemy.m_DisplayName).m_gametext[0]
        except:
            continue
        try:
            item_id = enemy_drop_id.get_row(enemy.m_StealReward).m_ItemId[0]
            assert enemy_drop_id.get_row(enemy.m_StealReward).m_DropRates[0] == 100
            row = item_list.get_row(item_id)
            steal_reward = gametext_item.get_row(row.m_NameID).m_gametext[0]
        except:
            steal_reward = ''

        e = Enemy(name, enemy.m_MaxSLD, enemy.m_MaxHP, enemy.m_MaxSP,
                  enemy.m_AtkP, enemy.m_DefP, enemy.m_AtkM, enemy.m_DefM,
                  enemy.m_Agi, enemy.m_Crt, enemy.m_CrtDef,
                  enemy.m_Hit, enemy.m_Avd, enemy.m_DamageRate,
                  enemy.m_Exp, enemy.m_JP, enemy.m_Money,
                  enemy.m_StealLeafNum, steal_reward)
        lst = list(str(getattr(e, x)) for x in e.__dataclass_fields__.keys())
        csvwriter.writerow(lst)

    output.close()


def spoiler_stats(path):
    players = load_player_stats()
    outfile = path / 'spoiler_pc_stats.csv'
    output = open(outfile, 'w')
    csvwriter = csv.writer(output)
    headers = ['PC', 'HP (min)', 'HP (max)', 'SP (min)', 'SP (max)',
               'PAtk (min)', 'PAtk (max)',
               'EAtk (min)', 'EAtk (max)',
               'PDef (min)', 'PDef (max)',
               'EDef (min)', 'EDef (max)',
               'Acc (min)', 'Acc (max)',
               'Speed (min)', 'Speed (max)',
               'Crit (min)', 'Crit (max)',
               'Eva (min)', 'Eva (max)']
    csvwriter.writerow(headers)

    def write_stats(name, data=None):
        if data is None:
            data = players[name]
        lst = [name, data.base_values.hp, data.max_values.hp,
               data.base_values.sp, data.max_values.sp,
               data.base_values.atkp, data.max_values.atkp,
               data.base_values.atkm, data.max_values.atkm,
               data.base_values.defp, data.max_values.defp,
               data.base_values.defm, data.max_values.defm,
               data.base_values.hit, data.max_values.hit,
               data.base_values.agi, data.max_values.agi,
               data.base_values.crt, data.max_values.crt,
               data.base_values.avd, data.max_values.avd]
        csvwriter.writerow(map(str, lst))

    write_stats('MC (Prologue)', players['MC_Prologue'])
    write_stats('MC (Warrior)', players['MC_Warrior'])
    write_stats('MC (Merchant)', players['MC_Merchant'])
    write_stats('MC (Thief)', players['MC_Thief'])
    write_stats('MC (Apothecary)', players['MC_Apothecary'])
    write_stats('MC (Hunter)', players['MC_Hunter'])
    write_stats('MC (Cleric)', players['MC_Cleric'])
    write_stats('MC (Scholar)', players['MC_Scholar'])
    write_stats('MC (Dancer)', players['MC_Dancer'])
    write_stats('Viator')
    write_stats('Reime')
    write_stats('Ludo')
    write_stats('Carinda')
    write_stats('Celsus')
    write_stats('Heidne')
    write_stats('Esperre')
    write_stats('Macy')
    write_stats('Phenn')
    write_stats('Delitia')
    write_stats('Pius')
    write_stats('Laurana')
    write_stats('Xerc')
    write_stats('Alexia')
    write_stats('Goodwin')
    write_stats('Saoirse')
    write_stats('Olberic')
    write_stats('Tressa')
    write_stats('Therion')
    write_stats('Alfyn')
    write_stats("H'aanit")
    write_stats('Ophilia')
    write_stats('Cyrus')
    write_stats('Primrose')
    write_stats('Bargello')
    write_stats('Alaune')
    write_stats('Richard')
    write_stats('Solon')
    write_stats('Eltrix')
    write_stats('Rondo')
    write_stats('Tatloch')
    write_stats('Stia')
    write_stats('Sazantos')
    write_stats('El')
    write_stats('Isla')

    output.close()
