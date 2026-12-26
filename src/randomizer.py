import json
import os
import random
import shutil
from dataclasses import dataclass
from pathlib import Path

from battles import scale_battles
from items import Items
from pak import Mod
from pc_stats import PcStats
from quality_of_life import *
from recruits import Recruits
from shields import adapt_shields
from skills import Skills
from spoilers import *
from ultimate_techniques import UltimateTechniques
from weapons import Weapons


class RNGSeed:
    def __init__(self, seed):
        self.seed = seed
        self._current_seed = seed

    def set_seed(self):
        random.seed(self._current_seed)
        self._current_seed += 1


class Randomizer:
    def initialize(self, settings, path):
        Mod.set_rootdir(path)
        Mod.initialize()

        self._seed = RNGSeed(settings['seed'])
        self.out_path = Path(f'seed_{self._seed.seed}')
        if self.out_path.exists():
            shutil.rmtree(self.out_path)
        os.makedirs(self.out_path)

        with open(self.out_path / 'settings.json', 'w') as file:
            json.dump(settings, file, indent=4)

        gametext = Mod.load_table('GameText/Localize/EN-US/SystemText/GameTextUI')
        new_game = gametext.get_row(96683)
        new_game.m_gametext[0] = 'RANDOMIZER'

        self.weapons = Weapons(settings)
        self.skills = Skills(settings)
        self.ultimate_techniques = UltimateTechniques(settings)
        self.recruits = Recruits(settings)
        self.pc_stats = PcStats(settings)
        self.items = Items(settings)

    def _run(self, obj, *args, **kwargs):
        self._seed.set_seed()
        obj.run(*args, **kwargs)

    def randomize(self):

        self._run(self.weapons)
        self._run(self.skills)
        self._run(self.ultimate_techniques)
        self._run(self.recruits)
        self._run(self.pc_stats)
        self._run(self.items)

    def miscellaneous(self, settings):
        if settings['qol_spurning_ribbon']:
            start_with_spurning_ribbon()

        if settings['qol_fast_travel']:
            early_fast_travel()

        if settings['qol_quick_wishvale']:
            quick_wishvale()

        if settings['qol_world_map_chests']:
            early_world_map_chests()

        if settings['qol_blue_chests']:
            early_blue_treasure_box_open()

        # if settings['qol_talk_to_animals']:
        #     early_talk_to_animals()

        if settings['qol_wishvale_free_buildings']:
            free_buildings()

        if settings['qol_wishvale_free_upgrades']:
            free_upgrades()

        if settings['path_actions_inquire']:
            path_actions_inquire()

        if settings['path_actions_entreat']:
            path_actions_entreat()

        if settings['path_actions_haggle']:
            path_actions_haggle()

        if settings['path_actions_purchase']:
            path_actions_purchase()

        if settings['path_actions_hire']:
            path_actions_hire()

        if settings['path_actions_recruit']:
            path_actions_recruit()

        if settings['path_actions_invite']:
            path_actions_invite()

        scale_battles(settings)

        if settings['shuffle_job_weapons'] or settings['shuffle_recruits']:
            self._seed.set_seed()
            adapt_shields(self.recruits, self.skills)

        ### TESTING
        # early_party_member_edit()

    def dump(self):
        spoiler_recruits(self.recruits, self.out_path)
        spoiler_skills(self.skills, self.out_path)
        spoiler_enemy_stats(self.out_path)
        spoiler_stats(self.out_path)
        self.items.dump_spoilers(self.out_path)

        pak_name = self.out_path / 'rando_P.pak'
        Mod.dump_pak(pak_name)
        print("Finished")
