# -*- mode: python -*-

block_cipher = None

a = Analysis(
    [
        'gui.py',
        'release.py',
        'src/assets.py',
        'src/battles.py',
        'src/databases.py',
        'src/equipment.py',
        'src/items.py',
        'src/msg_pack.py',
        'src/pak.py',
        'src/pc_stats.py',
        'src/quality_of_life.py',
        'src/randomizer.py',
        'src/rando.py',
        'src/recruits.py',
        'src/shields.py',
        'src/skills.py',
        'src/spoilers.py',
        'src/table.py',
        'src/ultimate_techniques.py',
        'src/utility.py',
        'src/weapons.py',
    ],
    pathex=[],
    binaries=[],
    datas=[
        ('json/*.json', 'json'),
        ('csv/*.csv', 'csv'),
    ],
    hiddenimports=[],
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False
)

pyz = PYZ(
    a.pure,
    a.zipped_data,
    cipher=block_cipher,
    name='mybuild'
)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='ZORT.exe',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    runtime_tmpdir=None,
    console=False
)
