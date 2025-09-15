"""版本信息管理模块"""

# 主版本号
VERSION_MAJOR = 1

# 次版本号
VERSION_MINOR = 0

# 修订号
VERSION_PATCH = 0

# 开发状态，可选值：'alpha', 'beta', 'rc', 'final'
VERSION_STATUS = 'final'

# 构建号
BUILD_NUMBER = 1

def get_version_string(include_build: bool = False) -> str:
    """获取版本号字符串"""
    version = f"{VERSION_MAJOR}.{VERSION_MINOR}.{VERSION_PATCH}"
    
    if VERSION_STATUS != 'final':
        version = f"{version}-{VERSION_STATUS}"
        
    if include_build:
        version = f"{version}.{BUILD_NUMBER}"
        
    return version

def get_version_info() -> dict:
    """获取完整的版本信息"""
    return {
        'major': VERSION_MAJOR,
        'minor': VERSION_MINOR,
        'patch': VERSION_PATCH,
        'status': VERSION_STATUS,
        'build': BUILD_NUMBER,
        'string': get_version_string(),
        'string_with_build': get_version_string(True)
    }

# 最低支持的系统版本
MINIMUM_MACOS_VERSION = '10.13.0'
MINIMUM_WINDOWS_VERSION = '10.0.17763.0'  # Windows 10 1809

# 构建信息
BUILD_INFO = {
    'macos': {
        'deployment_target': MINIMUM_MACOS_VERSION,
        'architectures': ['x86_64', 'arm64'],
        'sdk_version': '11.0',
    },
    'windows': {
        'minimum_version': MINIMUM_WINDOWS_VERSION,
        'architectures': ['x86_64'],
    }
} 