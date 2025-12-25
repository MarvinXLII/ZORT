import csv
import json
import random
from dataclasses import dataclass

from enum import Enum
from pak import Mod
from rando import Rando
from typing import Optional
from utility import get_filename
from weapons import WeaponType


@dataclass
class Skill:
    sid: int
    count: int
    weapon: int
    magic: int
    group: int
    status: bool
    heal: bool
    song: bool
    dance: bool
    poison: bool
    not_essential: Optional[bool] = False


@dataclass
class Support:
    sid: int
    count: int
    not_essential: Optional[bool] = False


class Player:
    def __init__(self, *idx, n_skills=7, n_support=4):
        self.idx = idx

        self.skills = []
        self.support = []
        self.n_skills = n_skills
        self.n_support = n_support

        skillboard = Mod.load_table('SkillBoard/SkillBoardData')
        self.board = skillboard.get_row(idx[0])

        chara_player = Mod.load_table('Character/CharaPlayer')
        player = chara_player.get_row(self.board.m_PlayerID)

        jobs = Mod.load_table('Character/JobID')
        self.job = jobs.get_row(player.m_JobID)

        self.weapon = WeaponType(self.job.m_BaseWeapon)
        self.subweapon = WeaponType(self.job.m_SubWeapon)

    def vanilla_skills(self, skills):
        for i in range(self.n_skills):
            self.skills.append(skills[self.board.m_SkillID[i]])

    def vanilla_support(self, support):
        for i in range(self.n_support):
            self.support.append(support[self.board.m_SupportSkillID[i]])

    def finalize_skills(self):
        skillboard = Mod.load_table('SkillBoard/SkillBoardData')

        random.shuffle(self.skills)

        for i in self.idx:
            board = skillboard.get_row(i)

            for j, skill in enumerate(self.skills):
                board.m_SkillID[j] = skill.sid
                board.m_CanNotEssential[j] = skill.not_essential

    def finalize_support(self):
        skillboard = Mod.load_table('SkillBoard/SkillBoardData')

        random.shuffle(self.support)

        for i in self.idx:
            board = skillboard.get_row(i)

            for j, support in enumerate(self.support):
                board.m_SupportSkillID[j] = support.sid
                board.m_CanNotSupportEssential[j] = support.not_essential

    def add_skill(self, skill):
        self.skills.append(skill)

    def add_support(self, support):
        self.support.append(support)

    def is_skill_vacant(self):
        return len(self.skills) < self.n_skills

    def is_support_vacant(self):
        return len(self.support) < self.n_support

    def is_weapon_compatible(self, weapon):
        return self.weapon == weapon or self.subweapon == weapon


class Skills(Rando):
    def __init__(self, settings):
        self._shuffle_skills = settings['shuffle_skills']
        self._shuffle_support = settings['shuffle_support']
        self.players = {}

    def run(self):
        self.players = load_players()
        skills = load_skills(self.players)
        support = load_support(self.players)
        candidates = list(self.players.values())

        if self._shuffle_skills:
            groups_weapons = json.load(open(get_filename('json/skills_groups_weapons.json'), 'r'))
            groups_other = json.load(open(get_filename('json/skills_groups_other.json'), 'r'))
            random.shuffle(groups_weapons)
            random.shuffle(groups_other)
            groups_weapons.sort(key=lambda x: -x[0])
            groups_other.sort(key=lambda x: -x[0])

            weights = [False] * len(self.players)

            def fill_slots(group, n):
                slots = iter(random.sample(candidates, counts=weights, k=n))
                if len(group) > 1:
                    for _ in range(n):
                        g = random.sample(group, 1)[0]
                        s = next(slots)
                        s.add_skill(skills[g])
                else:
                    for _ in range(n):
                        s = next(slots)
                        s.add_skill(skills[group[0]])

            unfilled = 0
            for n, group in groups_weapons:
                weapon = WeaponType(skills[group[0]].weapon)
                for i, pc in enumerate(candidates):
                    weights[i] = pc.is_skill_vacant() and pc.is_weapon_compatible(weapon)

                # Unlikely (but possible) to have not enough slots for the number of skills
                # Keep track of these and replace them later with skills independent of weapon type
                if n > sum(weights):
                    unfilled += n - sum(weights)
                    n = sum(weights)
                if n > 0:
                    fill_slots(group, n)

            for n, group in groups_other:
                for i, pc in enumerate(candidates):
                    weights[i] = pc.is_skill_vacant()
                # Bias additional skills towards rare skills
                if unfilled > 0 and random.random() < 1./n/n:
                    n += 1
                    unfilled -= 1
                fill_slots(group, n)

            for pc in self.players.values():
                pc.finalize_skills()

        else:
            # Load vanilla skills just for spoiler log
            for player in self.players.values():
                player.vanilla_skills(skills)

        if self._shuffle_support:
            remaining = [pc.n_support for pc in self.players.values()]
            weights = [i > 0 for i in remaining]
            indices = list(range(len(self.players)))
            sup_candidates = list(support.keys())
            sup_candidates.sort(key=lambda x: -support[x].count)
            for x in sup_candidates:
                candidate = support[x]
                if candidate.sid == 0: continue
                idx = random.sample(indices, counts=weights, k=candidate.count)
                for i in idx:
                    remaining[i] -= 1
                    if remaining[i] == 0:
                        weights[i] = False
                    assert candidates[i].is_support_vacant()
                    candidates[i].add_support(candidate)

            for pc in self.players.values():
                pc.finalize_support()

        else:
            # Load vanilla support just for spoiler log
            for player in self.players.values():
                player.vanilla_support(support)


def load_players():
    return {
        # MC jobs
        'MC_Warrior': Player(901),
        'MC_Apothecary': Player(902),
        'MC_Thief': Player(903),
        'MC_Scholar': Player(904),
        'MC_Cleric': Player(905),
        'MC_Hunter': Player(906),
        'MC_Merchant': Player(907),
        'MC_Dancer': Player(908),
        # MC prologue
        'MC_Prologue': Player(909, n_skills=2, n_support=0),
        # PCs
        'Viator': Player(2015),
        'Reime': Player(2016),
        'Ludo': Player(2017),
        'Carinda': Player(2018),
        'Celsus': Player(2019),
        'Heidne': Player(2020),
        'Esperre': Player(2021),
        'Macy': Player(2022),
        'Phenn': Player(2023),
        'Delitia': Player(2024),
        'Pius': Player(2025),
        'Laurana': Player(2026, 2050),
        'Xerc': Player(2027),
        'Alexia': Player(2028),
        'Goodwin': Player(2029),
        'Saoirse': Player(2030),
        'Olberic': Player(2031, 2055),
        'Tressa': Player(2032),
        'Therion': Player(2033),
        'Alfyn': Player(2034),
        "H'aanit": Player(2035),
        'Ophilia': Player(2036),
        'Cyrus': Player(2037),
        'Primrose': Player(2038),
        'Bargello': Player(2039),
        'Alaune': Player(2040),
        'Richard': Player(2041),
        'Solon': Player(2042),
        'Eltrix': Player(2043),
        'Rondo': Player(2044),
        'Tatloch': Player(2045),
        'Stia': Player(2046, 2051),
        'Sazantos': Player(2047, 2052, 2054, 2056, 2057),
        'El': Player(2048, 2053),
        'Isla': Player(2049),
    }


def load_skills(players):
    skills = {}
    csvfile = open(get_filename('csv/skills.csv'), 'r')
    csv_reader = csv.reader(csvfile)
    headers = next(csv_reader)
    for row in csv_reader:
        _, i, c, w, m, g, st, h, s, d, p, *_ = row
        assert int(c) > 0
        sk = Skill(int(i), int(c), int(w), int(m), int(g),
                   st == 'True', h == 'True',
                   s == 'True', d == 'True', p == 'True')
        skills[sk.sid] = sk

    skillboard = Mod.load_table('SkillBoard/SkillBoardData')
    for pc in players.values():
        row = skillboard.get_row(pc.idx[0])
        if row.m_id in [909, 2050]: continue
        for i, skill in enumerate(row.m_SkillID):
            if skill == 0: break
            skills[skill].not_essential |= row.m_CanNotEssential[i]

    return skills


def load_support(players):
    support = {}

    csvfile = open(get_filename('csv/support.csv'), 'r')
    csv_reader = csv.reader(csvfile)
    next(csv_reader)
    for i, c, *_ in csv_reader:
        sp = Support(int(i), int(c))
        assert int(c) > 0
        support[sp.sid] = sp
    csvfile.close()

    skillboard = Mod.load_table('SkillBoard/SkillBoardData')
    for pc in players.values():
        row = skillboard.get_row(pc.idx[0])
        if row.m_id in [909, 2050]: continue
        for i, skill in enumerate(row.m_SupportSkillID):
            if skill == 0: break
            support[skill].not_essential |= row.m_CanNotSupportEssential[i]

    return support
