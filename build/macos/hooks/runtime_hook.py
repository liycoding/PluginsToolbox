"""macOS运行时钩子"""
import os
import sys

# 设置最低macOS版本要求
if sys.platform == 'darwin':
    # 从版本信息模块获取最低版本要求
    try:
        from build.common.version import BUILD_INFO
        os.environ['MACOSX_DEPLOYMENT_TARGET'] = BUILD_INFO['macos']['deployment_target']
    except ImportError:
        # 如果无法导入，使用默认值
        os.environ['MACOSX_DEPLOYMENT_TARGET'] = '10.13'

# 设置库搜索路径
if getattr(sys, 'frozen', False):
    # 获取应用程序包的路径
    if sys.platform == 'darwin':
        # macOS应用程序包结构
        bundle_dir = os.path.normpath(os.path.join(
            os.path.dirname(sys.executable),
            '..',
            'Resources'
        ))
    else:
        bundle_dir = os.path.dirname(sys.executable)
        
    # 添加库路径
    lib_dirs = [
        os.path.join(bundle_dir, 'lib'),
        os.path.join(bundle_dir, 'plugins'),
        bundle_dir,
    ]
    
    # 更新PATH环境变量
    os.environ['PATH'] = os.pathsep.join(
        lib_dirs + [os.environ.get('PATH', '')]
    )
    
    # 更新PYTHONPATH
    sys.path.extend(lib_dirs)
    
    # 设置应用程序根目录
    os.environ['APP_ROOT'] = bundle_dir 