from pak import Mod
from enum import Enum
from dataclasses import dataclass
from typing import Optional
from weapons import WeaponType
import random


def adapt_shields(recruits, skills):
    enemies = Mod.load_table('Enemy/EnemyID')
    shields = Mod.load_table('Enemy/EnemyWeakID')

    stia = recruits.replaced_by['Stia'] if recruits.replaced_by else 'Stia'
    celsus = recruits.replaced_by['Celsus'] if recruits.replaced_by else 'Celsus'
    macy = recruits.replaced_by['Macy'] if recruits.replaced_by else 'Macy'
    alexia = recruits.replaced_by['Alexia'] if recruits.replaced_by else 'Alexia'
    phenn = recruits.replaced_by['Phenn'] if recruits.replaced_by else 'Phenn'

    bins = {i: [] for i in range(1, 9)}
    for row in shields.iter_rows():
        for i, v in enumerate(row.m_ResistWeapon):
            if v == 1: # not sure what other positive values do
                assert i in bins
                bins[i].append(row.m_id)

    available_weapons = set()
    def set_weapons(key):
        pc = skills.players[key]
        available_weapons.add(pc.job.m_BaseWeapon)
        if pc.job.m_SubWeapon != WeaponType.NONE.value:
            available_weapons.add(pc.job.m_SubWeapon)

    def get_types(mid):
        row = shields.get_row(mid)
        return {i for i, v in enumerate(row.m_ResistWeapon) if v == 1}

    # This is recursive, but should never get that deep.
    # Every pair of weapons exists, hence default of 2.
    # Bigger concerns are just sorting candidates, which can be several thousand in size
    # (but even that seems pretty quick for now).
    def update_physical_shields(mid, weapons=None, target=2):
        if weapons is None:
            weapons = available_weapons

        if not weapons:
            return False

        if len(weapons) < target:
            target = len(weapons)

        row = enemies.get_row(mid)
        sh = get_types(row.m_WeakID)
        if len(sh.intersection(weapons)) >= target:
            return

        weapons = sorted(weapons)
        random.shuffle(weapons)
        candidates = set(bins[weapons[0]])
        for w in weapons[1:target]:
            candidates = candidates.intersection(bins[w])

        if not candidates:
            # Should never get here, but included just in case
            success = False
            while not success:
                success = update_physical_shields(weapons[1:])
            return True

        candidates = sorted(candidates)
        row.m_WeakID = random.sample(candidates, k=1)[0]
        return True

    ### PROLOGUE
    available_weapons.clear()
    set_weapons('MC_Prologue')
    update_physical_shields(98021) # Watch Captain Fried

    available_weapons.clear()
    set_weapons('MC_Prologue')
    set_weapons('Phenn')
    set_weapons('Stia')
    update_physical_shields(98008, target=2) # Scarlet Wings
    update_physical_shields(98002, target=4) # Emerald Direwolf

    available_weapons.clear()
    set_weapons('MC_Prologue')
    set_weapons('Phenn')
    set_weapons('Laurana')
    update_physical_shields(98020, target=3) # Scarlet Wings Corporal
    update_physical_shields(98030, target=3) # Scarlet Wings

    # Forest
    prologue_random_encounters = [
        32334, # Scaled Viper
        32343, # Marmot
        32344, # Shambling Weed
    ]
    available_weapons.clear()
    set_weapons('MC_Prologue')
    set_weapons('Stia')
    set_weapons(stia)
    for enc in prologue_random_encounters:
        update_physical_shields(enc, target=4)

    # Cerulean Cavern
    prologue_random_encounters = [
        32393, # White Bat
        32347, # Howler
        32345, # Wolf
    ]
    available_weapons.clear()
    set_weapons('MC_Prologue')
    set_weapons('Stia')
    set_weapons('Phenn')
    set_weapons(stia)
    for enc in prologue_random_encounters:
        update_physical_shields(enc, target=3)

    ### OVERWORLD
    overworld_random_encounters = [
        32300, # Flatlands Froggen I
        98943, # Flatlands Froggen I
        32301, # Flatlands Froggen II
        98944, # Flatlands Froggen II
        32302, # Meep
        32303, # Aggressive Ant
        32304, # Night Raven
        # 32305, # Dire Night Raven
        # 99060, # Dire Night Raven
        32306, # Shaggy Meep
        32307, # Wanderweed

        32346, # Shadow Wisp
        99081, # Shadow Wisp
        32349, # Forest Ratkin I
        98954, # Forest Ratkin I

        32353, # Majestic Marmot
        99069, # Majestic Marmot
        32354, # Mossy Meep
        32355, # Spud Bug

        32379, # Snow Marmot
        99082, # Snow Marmot
        32380, # White Howler
        99079, # White Howler
        32382, # Ash Raven

        32383, # Ice Lizardman I
        98967, # Ice Lizardman I
        32384, # Ice Lizardman II
        32388, # Frostwing Serpent
        32389, # Snow Lizard
        32390, # Majestic Snow Marmot
    ]

    available_weapons.clear()
    set_weapons(stia)
    for enc in overworld_random_encounters:
        weapons = sorted(available_weapons)
        update_physical_shields(enc, weapons, target=1)

    ### CHAPTER 1
    available_weapons.clear()
    set_weapons(stia)
    set_weapons(celsus)
    set_weapons(macy)
    set_weapons(alexia)
    update_physical_shields(98246) # Spiked Skink (boss for recruiting "Phenn")
    set_weapons(phenn)

    # Chapter 1:  Master of Wealth
    update_physical_shields(5000) # Burly Blackrobe
    update_physical_shields(5001) # Blackrobe
    update_physical_shields(5002) # Captain Tristan
    update_physical_shields(5003) # Mercenary
    # Chapter 1: Master of Power
    update_physical_shields(5011) # Abnormal Ruffian
    update_physical_shields(5012) # Al the Servant
    # Chapter 1: Master of Fame
    update_physical_shields(5025) # Aide (Vanguard)
    update_physical_shields(5026) # Aide (Rearguard)

    ### Bestower of All Ch. 7: Sazantos
    available_weapons.clear()
    set_weapons('Sazantos')
    update_physical_shields(98040) # Cardinal
    update_physical_shields(99128) # Cardinal
    update_physical_shields(99129) # Cardinal
    update_physical_shields(98041) # Cardinal Teragraf
