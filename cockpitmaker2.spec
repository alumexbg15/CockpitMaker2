# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

datas = collect_data_files('customtkinter') + [
    ('sources/graphics', 'sources/graphics'),
    ('docs', 'docs'),
    ('bin/arduino-cli.exe', 'bin'),
    ('sketches', 'sketches'),
    ('firmware_presets', 'firmware_presets'),
    ('version_leonardo_r3/firmware_leonardo_r3', 'version_leonardo_r3/firmware_leonardo_r3'),
    ('firmware_buttonbox/perfiles_circuitos', 'firmware_buttonbox/perfiles_circuitos'),
    ('perfiles', 'perfiles'),
]

hiddenimports = collect_submodules('customtkinter') + ['PIL._tkinter_finder', 'serial.tools.list_ports']

a = Analysis(
    ['cockpitmaker2_app.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='CockpitMaker2',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='sources/graphics/logo_cockpitmaker2.ico',
)
