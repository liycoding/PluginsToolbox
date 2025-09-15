import os
import sys
import logging
import platform
from typing import Dict, List

logger = logging.getLogger(__name__)

class PathManager:
    def __init__(self):
        self.system = platform.system()
        self.app_name = "PluginsToolbox"
        
        # 定义基础目录结构
        self.base_dirs = self._init_base_dirs()
        # 定义每个基础目录下的子目录
        self.sub_dirs = {
            'app_support': [
                'plugins',      # 插件目录
                'documents',    # 用户文档
                'data',        # 应用数据
                'backups',     # 备份文件
                'resources'    # 资源文件
            ],
            'cache': [
                'temp',        # 临时文件
                'thumbnails',  # 图片缩略图
                'downloads'    # 下载文件
            ],
            'preferences': [
                'settings',    # 应用设置
                'plugins'      # 插件配置
            ],
            'logs': [
                'app',         # 应用日志
                'plugins',     # 插件日志
                'debug'        # 调试日志
            ]
        }
    
    def _init_base_dirs(self) -> Dict[str, str]:
        """初始化基础目录路径"""
        if self.system == "Darwin":  # macOS
            return {
                #'app_support': os.path.expanduser(f"~/Library/Application Support/{self.app_name}"),
                'app_support': os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')),  # 工程根目录
                'cache': os.path.expanduser(f"~/Library/Caches/{self.app_name}"),
                'preferences': os.path.expanduser(f"~/Library/Preferences/{self.app_name}"),
                'logs': os.path.expanduser(f"~/Library/Logs/{self.app_name}")
            }
        elif self.system == "Windows":
            return {
                'app_support': os.path.join(os.getenv("APPDATA"), self.app_name),
                'cache': os.path.join(os.getenv("LOCALAPPDATA"), self.app_name, "Cache"),
                'preferences': os.path.join(os.getenv("APPDATA"), self.app_name, "Config"),
                'logs': os.path.join(os.getenv("LOCALAPPDATA"), self.app_name, "Logs")
            }
        else:  # Linux
            base = os.path.expanduser(f"~/.{self.app_name.lower()}")
            return {
                'app_support': os.path.join(base, "data"),
                'cache': os.path.join(base, "cache"),
                'preferences': os.path.join(base, "config"),
                'logs': os.path.join(base, "logs")
            }
    
    def ensure_directories(self) -> None:
        """确保所有必要的目录结构存在"""
        try:
            # 1. 创建基础目录
            for dir_type, dir_path in self.base_dirs.items():
                os.makedirs(dir_path, exist_ok=True)
                logger.debug(f"Ensured base directory: {dir_path}")
                
                # 2. 创建子目录
                if dir_type in self.sub_dirs:
                    for sub_dir in self.sub_dirs[dir_type]:
                        full_path = os.path.join(dir_path, sub_dir)
                        os.makedirs(full_path, exist_ok=True)
                        logger.debug(f"Ensured sub directory: {full_path}")
        
        except Exception as e:
            logger.error(f"Failed to create directory structure: {str(e)}")
            raise
    
    def get_path(self, dir_type: str, *sub_paths: str) -> str:
        """获取特定类型目录下的路径"""
        if dir_type not in self.base_dirs:
            raise ValueError(f"Unknown directory type: {dir_type}")
            
        # 获取基础目录路径
        path = self.base_dirs[dir_type]
        
        # 如果提供了子路径，添加到路径中
        if sub_paths:
            path = os.path.join(path, *sub_paths)
            
        # 确保目录存在
        os.makedirs(os.path.dirname(path) if os.path.splitext(path)[1] else path, exist_ok=True)
        
        return path
    
    def cleanup_cache(self, max_age_days: int = 7) -> None:
        """清理过期的缓存文件"""
        # 实现缓存清理逻辑
        pass 