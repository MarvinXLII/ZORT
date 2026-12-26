import random
from dataclasses import dataclass
from enum import Enum
from typing import Optional

from equipment import get_similar_weapon
from rando import Rando
from pak import Mod


class WeaponType(Enum):
    NONE = 0
    SWORD = 1
    POLEARM = 2
    DAGGER = 3
    AXE = 4
    BOW = 5
    STAFF = 6
    TOME = 7
    FAN = 8


@dataclass
class Weapon:
    weapon: WeaponType
    attack: int


class JobWeapons:
    def __init__(self, job):
        self.job = job

        gametext_pc = Mod.load_table('GameText/Localize/EN-US/SystemText/GameTextPC')
        self.name = gametext_pc.get_row(self.job.m_JobName).m_gametext[0]

        w = WeaponType(self.job.m_BaseWeapon)
        self._weapon = Weapon(w, self.job.m_BaseAttackSkill)

        w = WeaponType(self.job.m_SubWeapon)
        self._subweapon = Weapon(w, self.job.m_SubAttackSkill)

        self._weapons = []

    @property
    def weapon(self):
        if len(self._weapons) >= 1:
            return self._weapons[0]
        return self._weapon

    @property
    def subweapon(self):
        if len(self._weapons) >= 2:
            return self._weapons[1]
        return self._subweapon

    def clear_weapons(self):
        self._weapons = []

    def add_weapon(self, weapon):
        assert len(self._weapons) < 2
        if len(self._weapons) == 0:
            self._weapons.append(weapon)
            return True
        if self._weapons[0].weapon == weapon.weapon:
            return False
        self._weapons.append(weapon)
        return True

    def replace_weapon(self, weapon):
        assert len(self._weapons) > 0
        self._weapons[0] = weapon

    def finalize(self):
        if len(self._weapons) == 0:
            return
        assert self._weapons[0].weapon != self._weapons[1].weapon
        assert len(self._weapons) == 2
        if self._weapons[0].weapon == WeaponType.NONE:
            self._weapons[0], self._weapons[1] = self._weapons[1], self._weapons[0]
        self.job.m_BaseWeapon = self._weapons[0].weapon.value
        self.job.m_BaseAttackSkill = self._weapons[0].attack
        self.job.m_SubWeapon = self._weapons[1].weapon.value
        self.job.m_SubAttackSkill = self._weapons[1].attack


class Weapons(Rando):
    def __init__(self, settings):
        self._shuffle = settings['shuffle_job_weapons']

    def run(self):
        if not self._shuffle:
            return

        job_id = {}
        jobs = Mod.load_table('Character/JobID')
        for row in jobs.iter_rows():
            if row.m_id == 0: continue
            job_id[row.m_id] = JobWeapons(row)
        novice_architect = job_id[21]
        architect = job_id[18]

        slots = [slot for key, slot in job_id.items() if key != novice_architect.job.m_id]
        candidates = []
        for slot in slots:
            candidates.append(slot.weapon)
            candidates.append(slot.subweapon)

        # Keep mc slot separate, later must guarantee that these have
        # 2 weapons (neither slot empty) to prevent confusion when picking
        # the MC's job near the end of the prologue.
        mc_slots = slots[:8]
        other_slots = slots[8:]
        random.shuffle(other_slots)

        while True:
            random.shuffle(candidates)
            # Move empty slots to the end, ensuring none of them end up on the MC's slots
            candidates.sort(key=lambda x: x.weapon == WeaponType.NONE)

            for slot in mc_slots + other_slots:
                slot.clear_weapons()

            # Fill slots
            i = 0
            unfilled = []
            used = [False] * len(candidates)
            for _ in range(2):
                for slot in mc_slots + other_slots:
                    while used[i]:
                        i += 1
                    for j in range(i, len(candidates)):
                        if used[j]:
                            continue
                        added = slot.add_weapon(candidates[j])
                        if added:
                            used[j] = True
                            break
                    else:
                        unfilled.append(slot)

            # Ensure mc slots have at least 1 of each weapon
            w = set()
            for slot in mc_slots:
                w.add(slot.weapon.weapon)
                if slot.subweapon:
                    w.add(slot.subweapon.weapon)
            if len(w) == 8:
                break

        if unfilled: # max 4 unfilled slots
            unused_candidates = [c for c in candidates if not used[i]]
            assert len(unfilled) == len(unused_candidates)
            for slot in unfilled:
                for s in other_slots:
                    if slot.weapon != s.weapon and slot.weapon != s.subweapon:
                        for i, c in enumerate(unused_candidates):
                            if c is not None and s.weapon != c and s.subweapon != c:
                                slot.add_weapon(s.weapon)
                                s.replace_weapon(c)
                                unused_candidates[i] = None
                                break
                        break

        for slot in slots:
            slot.finalize()

        for slot in mc_slots:
            assert slot.weapon.weapon != slot.subweapon.weapon
            assert slot.weapon.weapon != WeaponType.NONE
            assert slot.subweapon.weapon != WeaponType.NONE

        # Make Architect and Novice Architect have the same weapon (since they will have the same skills)
        novice_architect.add_weapon(architect.weapon)
        novice_architect.add_weapon(architect.subweapon)
        novice_architect.finalize()

        # Update weapons
        chara_player = Mod.load_table('Character/CharaPlayer')
        for pc in chara_player.iter_rows():
            if pc.m_JobID == 0:
                continue

            weapon = job_id[pc.m_JobID].weapon.weapon
            if weapon != WeaponType.NONE:
                pc.m_EquipDef[0] = get_similar_weapon(pc.m_EquipDef[0], weapon_type_id=weapon.value)

            weapon = job_id[pc.m_JobID].subweapon.weapon
            if weapon != WeaponType.NONE:
                pc.m_EquipDef[1] = get_similar_weapon(pc.m_EquipDef[1], weapon_type_id=weapon.value)
