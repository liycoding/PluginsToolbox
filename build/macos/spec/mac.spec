# -*- mode: python ; coding: utf-8 -*-
import sys
import os

# 添加项目根目录到路径
root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path.insert(0, root_dir)

from build.common.version import get_version_info, BUILD_INFO

# 获取版本信息
version_info = get_version_info()
macos_info = BUILD_INFO['macos']

block_cipher = None

# 收集所有需要的文件
added_files = [
    (os.path.join(root_dir, 'plugins'), 'plugins'),  # 插件目录
    # (os.path.join(root_dir, 'resources'), 'resources'),  # 资源文件目录
]

# 定义二进制文件
binaries = []

# 如果是macOS，添加FFmpeg
if sys.platform == 'darwin':
    # 尝试找到系统FFmpeg
    ffmpeg_paths = [
        '/usr/local/bin/ffmpeg',
        '/opt/homebrew/bin/ffmpeg',
        '/usr/bin/ffmpeg'
    ]
    
    ffmpeg_path = None
    for path in ffmpeg_paths:
        if os.path.exists(path):
            ffmpeg_path = path
            break
    
    if ffmpeg_path:
        binaries.append((ffmpeg_path, '.'))

a = Analysis(
    [os.path.join(root_dir, 'main.py')],
    pathex=[root_dir],
    binaries=binaries,
    datas=added_files,
    hiddenimports=[
        'tkinter',
        'PIL',
        'pydub',
        'logging',
        'json',
        'subprocess',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[os.path.join(os.path.dirname(__file__), '..', 'hooks', 'runtime_hook.py')],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='PluginsToolbox',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=True,
    target_arch='universal2',
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='PluginsToolbox',
)

# macOS特定配置
app = BUNDLE(
    coll,
    name='PluginsToolbox.app',
    icon=None,  # os.path.join(root_dir, 'resources', 'icon.icns')
    bundle_identifier='com.pluginstoolbox.app',
    info_plist={
        'CFBundleShortVersionString': version_info['string'],
        'CFBundleVersion': version_info['string_with_build'],
        'CFBundleName': 'PluginsToolbox',
        'CFBundleDisplayName': 'PluginsToolbox',
        'CFBundleIdentifier': 'com.pluginstoolbox.app',
        'CFBundlePackageType': 'APPL',
        'CFBundleSignature': '????',
        'LSMinimumSystemVersion': macos_info['deployment_target'],
        'NSHighResolutionCapable': True,
        'NSRequiresAquaSystemAppearance': False,  # 支持Dark Mode
    },
) 