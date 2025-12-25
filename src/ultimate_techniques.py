import random
from dataclasses import dataclass
from enum import Enum
from typing import Optional

from equipment import get_similar_weapon
from rando import Rando
from pak import Mod
from weapons import WeaponType

from utility import get_filename
import json


# TODO: clean this up, it's extremely messy
# Complicated because Macy's techique and MC's Aelfric's techniques
# have a different number of entries. Easiest to replace the PC id rather
# than the skill itself.
# Also UT names aren't correct when rings are received.
#
# IDEA: just swap all contents of ultimate skills in the Skill table
# would need to swap Macy's UT just with pc id (as originally done,
# but not with any of MC's UTs)
# this approach should address issues with incorrect names displayed
# when receiving a ring
class UltimateTechniques(Rando):
    def __init__(self, settings):
        self._shuffle = settings['shuffle_ultimate_techniques']

    def run(self):
        if not self._shuffle:
            return

        ultimate_skills = Mod.load_table('Skill/SpecialSkillGrowthList')

        # Weapons corresponding to an ultimate technique
        # keys are IDs of a PC (which are uniquely mapped to technique ids)
        c_weapons = {}
        with open(get_filename('json/ultimates.json'), 'r') as file:
            for k, v in json.load(file).items():
                c_weapons[int(k)] = set()
                if v == 'none':
                    pass
                elif v == 'magic':
                    c_weapons[int(k)].add(WeaponType.STAFF)
                    c_weapons[int(k)].add(WeaponType.TOME)
                    c_weapons[int(k)].add(WeaponType.FAN)
                elif v == 'sword':
                    c_weapons[int(k)].add(WeaponType.SWORD)
                elif v == 'dagger':
                    c_weapons[int(k)].add(WeaponType.DAGGER)
                elif v == 'axe':
                    c_weapons[int(k)].add(WeaponType.AXE)
                elif v == 'bow':
                    c_weapons[int(k)].add(WeaponType.BOW)
                elif v == 'polearm':
                    c_weapons[int(k)].add(WeaponType.POLEARM)
                elif v == 'fan':
                    c_weapons[int(k)].add(WeaponType.FAN)
                else:
                    sys.exit(f'Ultimate Skills: Case {v} not considered')

        chara_player = Mod.load_table('Character/CharaPlayer')
        jobs = Mod.load_table('Character/JobID')
        jobs_to_weapons = {row.m_id: set([WeaponType(row.m_BaseWeapon), WeaponType(row.m_SubWeapon)])
                           for row in jobs.iter_rows()}

        # weapons corresponding to a PC
        s_weapons = {}
        for row in chara_player.iter_rows():
            if row.m_id in c_weapons:
                s_weapons[row.m_id] = jobs_to_weapons[row.m_JobID]

        # slot: each PC/job
        # candidates: ultimate skill
        slots = dict()
        candidates = set()
        for row in ultimate_skills.iter_rows():
            if row.m_SpecialSkillID == 0:
                continue
            if row.m_SpecialSkillID == 60108:
                assert row.m_id == 3894
                break
            # Skip Aelfric's Favor and Aelfric's Grace
            # Not sure how to handle these!
            if row.m_SpecialSkillID == 9005:
                continue
            if row.m_SpecialSkillID == 905:
                continue
            if row.m_SpecialSkillID not in slots:
                slots[row.m_SpecialSkillID] = []
            slots[row.m_SpecialSkillID].append(row)
            candidates.add(row.m_SpecialSkillID)

        weights = {}
        for candidate in candidates:
            if not c_weapons[candidate]:
                weights[candidate] = [True] * len(slots)
            else:
                weights[candidate] = []
                for slot in slots.keys():
                    if c_weapons[candidate].intersection(s_weapons[slot]):
                        weights[candidate].append(True)
                    else:
                        weights[candidate].append(False)

        candidates = list(candidates)
        random.shuffle(candidates)
        candidates.sort(key=lambda x: sum(weights[x])) # increasing number of valid slots
        used = [False] * len(slots)
        indices = list(range(len(slots)))
        keys = list(slots.keys())
        give = {}
        for candidate in candidates:
            w = [wi and not used[i] for i, wi in enumerate(weights[candidate])]
            if sum(w) == 0:
                continue
            i = random.sample(indices, counts=w, k=1)[0]
            used[i] = True
            give[candidate] = keys[i]

        if sum(used) < len(slots):
            raise Exception

        # skill from candidate is given to the slot
        # HERE this means that the candidate's PC id
        # should be overwritten by the slots' PC id
        for c, s in give.items():
            for row in slots[c]:
                row.m_SpecialSkillID = s


        ##### ATTEMPTED NASTY workaround for updating UT names displayed when obtaining rings
        ##### It does fix the UT text displayed when getting a ring
        ##### but original UTs don't appear properly in the menu when updated like this

        # pc_to_skill = {}
        # skill_to_row = {}
        # for row in ultimate_skills.iter_rows():
        #     if row.m_SpecialSkillID not in pc_to_skill:
        #         pc_to_skill[row.m_SpecialSkillID] = row
        #     skill_to_row[row.m_SkillID] = row

        # skills = Mod.load_table('Skill/SkillID')
        # duplicates = {}
        # def duplicate(pcid, vanilla_skill_id):
        #     duplicates[vanilla_skill_id] = skills.duplicate(vanilla_skill_id)

        # def update(pcid, vanilla_skill_id):
        #     # set the vanilla skills name to the name of the rando's skill
        #     newname = skills.get_row(pc_to_skill[pcid].m_SkillID).m_Name
        #     row = skills.get_row(vanilla_skill_id)
        #     row.m_Name = newname

        # def finalize(pcid, vanilla_skill_id):
        #     skill_to_row[vanilla_skill_id].m_SkillID = duplicates[vanilla_skill_id].m_id

        # duplicate(901, 900408)
        # duplicate(902, 901172)
        # duplicate(903, 900411)
        # duplicate(904, 900730)
        # duplicate(906, 900417)
        # duplicate(907, 900420)
        # duplicate(908, 901173)

        # update(901, 900408)
        # update(902, 901172)
        # update(903, 900411)
        # update(904, 900730)
        # update(906, 900417)
        # update(907, 900420)
        # update(908, 901173)

        # finalize(901, 900408)
        # finalize(902, 901172)
        # finalize(903, 900411)
        # finalize(904, 900730)
        # finalize(906, 900417)
        # finalize(907, 900420)
        # finalize(908, 901173)
