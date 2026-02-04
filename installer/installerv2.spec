# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['D:/PycharmProjects/CakeBakerPyGame/installer/installerv2.pyw'],
    pathex=[],
    binaries=[],
    datas=[('D:/PycharmProjects/CakeBakerPyGame/installer/Cake Baker.zip', '.'), ('D:\\PycharmProjects\\CakeBakerPyGame\\installer\\icon.ico', '.')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='installerv2',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['D:\\PycharmProjects\\CakeBakerPyGame\\icon.ico'],
)
