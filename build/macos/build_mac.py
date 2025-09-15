#!/usr/bin/env python3
"""macOS应用打包脚本"""
import os
import sys
import subprocess
import platform
import shutil
from typing import List

# 添加项目根目录到路径
root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, root_dir)

from build.common.version import get_version_info, BUILD_INFO

def get_python_version() -> str:
    """获取Python版本信息"""
    return f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"

def get_macos_version() -> str:
    """获取macOS版本信息"""
    return platform.mac_ver()[0]

def run_command(cmd: List[str]) -> None:
    """运行命令并打印输出"""
    print(f"执行命令: {' '.join(cmd)}")
    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True
    )
    
    while True:
        output = process.stdout.readline()
        if output == '' and process.poll() is not None:
            break
        if output:
            print(output.strip())
    
    if process.returncode != 0:
        print("错误输出:")
        print(process.stderr.read())
        raise Exception(f"命令执行失败，返回码: {process.returncode}")

def check_environment():
    """检查构建环境"""
    # 检查Python版本
    python_version = tuple(map(int, get_python_version().split('.')))
    if python_version < (3, 8):
        raise Exception(f"需要Python 3.8或更高版本，当前版本: {get_python_version()}")
    
    # 检查macOS版本
    macos_version = get_macos_version().split('.')
    if macos_version < BUILD_INFO['macos']['deployment_target'].split('.'):
        raise Exception(
            f"当前macOS版本({get_macos_version()})低于目标版本"
            f"({BUILD_INFO['macos']['deployment_target']})"
        )
    
    # 检查FFmpeg
    try:
        result = subprocess.run(['ffmpeg', '-version'], 
                              capture_output=True, 
                              text=True)
        if result.returncode != 0:
            raise Exception("FFmpeg命令返回错误")
        print(f"FFmpeg版本: {result.stdout.splitlines()[0]}")
    except FileNotFoundError:
        raise Exception(
            "未找到FFmpeg，请使用Homebrew安装：\n"
            "brew install ffmpeg"
        )

def build_app():
    """构建macOS应用"""
    print(f"开始构建 PluginsToolbox v{get_version_info()['string']}")
    print(f"Python版本: {get_python_version()}")
    print(f"macOS版本: {get_macos_version()}")
    
    # 确保工作目录正确
    os.chdir(root_dir)
    
    # 检查环境
    check_environment()
    
    # 检查是否已安装必要的包
    try:
        import PyInstaller
    except ImportError:
        print("正在安装 PyInstaller...")
        run_command([sys.executable, "-m", "pip", "install", "pyinstaller"])
    
    # 清理之前的构建
    for dir_name in ['build', 'dist']:
        if os.path.exists(dir_name):
            print(f"清理 {dir_name} 目录...")
            shutil.rmtree(dir_name)
    
    # 运行PyInstaller
    spec_file = os.path.join('build', 'macos', 'spec', 'mac.spec')
    try:
        run_command(['pyinstaller', '--clean', spec_file])
        
        print("\n构建完成！")
        print("应用程序位置: dist/PluginsToolbox.app")
        
        # 显示应用程序大小
        app_path = os.path.join('dist', 'PluginsToolbox.app')
        if os.path.exists(app_path):
            total_size = 0
            for dirpath, dirnames, filenames in os.walk(app_path):
                for f in filenames:
                    fp = os.path.join(dirpath, f)
                    total_size += os.path.getsize(fp)
            print(f"应用程序大小: {total_size / (1024*1024):.1f} MB")
        
    except Exception as e:
        print(f"构建失败: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    build_app() 