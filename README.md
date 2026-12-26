## About

This is a randomizer for the Steam release of Octopath Traveler 0.

## Options

See the executable for full descriptions of each option. Options include:

* Shuffle recruited playable characters
* Shuffle job weapons
* Shuffle battle skills
* Shuffle support skills
* Shuffle ultimate techniques
* Shuffle/random job stats
* Shuffle chests
* Shuffle items from NPCs

Also included are various quality of life improvements:

* Start with a Spurning Ribbon
* 100\% success rates for various Path Actions
* No costs for buildings and upgrades in Wishvale
* Early Fast Travel and Area Research
* Unlocked blue chests

## Known Issues

* Not all Attack animations exists when weapons are shuffled. You may
  see a blank square during the Attack.

* Sazantos' tutorial won't pop up when recruited if the playable
  character recruitments are shuffled.

* Shuffled skills won't be set for playable characters during
  mandatory solo battles: Laurana, El, Sazantos, and Olberic. They
  will be set properly for normal battles.

* Enemy data dumped is the whole data file. Read it with caution, as
  it can be a bit misleading due to unused or even duplicate rows for
  enemies (e.g. see the multiple entries for Caits).

* Spoiler files for NPC items are mostly correct, but there may be
  a few lines labeled with the wrong path action (typically Combat
  when it should be Entreat).

## Usage

Firstly, the user must decrypt and unpack the game's Pak file (found
in `steam/Octopath_Traveler0/Content/Paks`). This can be done with
various tools such as FModel. The only files needed for the randomizer
are in `Octopath_Traveler0/Content/Local/DataBase`. You can delete the
other folders if desired.

After that, download and run the executable from the Releases
page. Load the game's unpacked files in the folder titled
`Octopath_Traveler0`. Select your desired options and press the
`Randomize` button. The randomizer will build a patch and dump it
along with spoilers into the folder `seed_###`. Copy the patch
`rando_P.pak` into the folder containing the game's Pak file, then
load the game. If done correctly, you will see `RANDOMIZER` instead of
`New Game` on the title screen.

To remove the mod, simply delete the `rando_P.pak` file from the
game's `Paks` folder.
