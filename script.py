import os
from gui import random_seed, load_path_file, randomize

from pathlib import Path
import hjson
import sys
sys.path.append('src')
import random
import argparse
from randomizer import Randomizer


def argumentParser():
    parser = argparse.ArgumentParser(description='Randomize Octopath Traveler 0')
    parser.add_argument(dest='settings', default=None, nargs='?', type=str,
                        help='Provide settings in a file')
    parser.add_argument('--seed', dest='seed', default=None, type=int,
                        help='Seed for the random number generator')
    parser.add_argument('--path', dest='path', default=None, type=str,
                        help='Path to Octopath_Traveler0')

    args = parser.parse_args()
    args = {k:v for k, v in vars(args).items()}

    if args['path'] is None:
        args['path'] = load_path_file()
        if args['path'] is None or not args['path'].exists():
            print('ERROR: Must set --path')
            parser.print_help(sys.stderr)
            sys.exit(1)

    if args['settings']:
        with open(args['settings'], 'r') as file:
            args['settings'] = hjson.load(file)

    if args['seed'] is None:
        args['seed'] = random_seed()

    return args


def main():
    args = argumentParser()
    if not args['settings']:
        args['settings'] = {
            "seed": args['seed'],
            "shuffle_skills": True,
            "shuffle_job_weapons": True,
            "shuffle_support": True,
            "shuffle_ultimate_techniques": True,
            "shuffle_recruits": True,
            "shuffle_recruits_include_el": True,
            "shuffle_recruits_include_sazantos": True,
            "pc_stats": "Random",
            "battles_scale_exp": 1,
            "battles_scale_jp": 2,
            "battles_scale_leaves": 1,
            "battles_scale_enemy_hp": 1,
            "battles_scale_enemy_phys_atk": 1,
            "battles_scale_enemy_elem_atk": 1,
            "battles_scale_enemy_phys_def": 1,
            "battles_scale_enemy_elem_def": 1,
            "battles_scale_enemy_accuracy": 1,
            "battles_scale_enemy_evasion": 1,
            "battles_scale_enemy_speed": 1,
            "battles_scale_enemy_crit": 1,
            "path_actions_inquire": True,
            "path_actions_entreat": True,
            "path_actions_purchase": True,
            "path_actions_haggle": True,
            "path_actions_hire": True,
            "path_actions_recruit": True,
            "path_actions_invite": True,
            "wishvale_free_buildings": True,
            "wishvale_free_upgrades": True,
            "qol_spurning_ribbon": True,
            "qol_fast_travel": True,
        }

    randomize(args['settings'], args['path'])


if __name__ == '__main__':
    main()
