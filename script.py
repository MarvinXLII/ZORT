import os
from gui import random_seed, load_path_file, randomize

from pathlib import Path
import json
import sys
sys.path.append('src')
import random
import argparse
from randomizer import Randomizer


def argumentParser():
    parser = argparse.ArgumentParser(description='Randomize Octopath Traveler 0')
    parser.add_argument(dest='settings', default='settings.json', nargs='?', type=str,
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

    settings_path = Path(args['settings'])
    if not settings_path.exists():
        print('ERROR: Must include settings.json file')
        parser.print_help(sys.stderr)
        sys.exit(1)

    return args


def main():
    args = argumentParser()

    with open(args['settings'], 'r') as file:
        settings = json.load(file)

    if args['seed'] is not None:
        settings['seed'] = args['seed']

    randomize(settings, args['path'])


if __name__ == '__main__':
    main()
