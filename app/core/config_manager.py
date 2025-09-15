import json
import os
import logging

logger = logging.getLogger(__name__)

class ConfigManager:
    """配置管理器类"""
    
    def __init__(self, path_manager):
        self.path_manager = path_manager
        self.config = {}
        self.config_file = os.path.join(
            self.path_manager.get_path('preferences', 'settings'),
            'config.json'
        )
        self._load_config()
    
    def _load_config(self):
        """加载配置文件"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
            else:
                # 创建默认配置
                self.config = {
                    'plugin_path': self.path_manager.get_path('app_support', 'plugins'),
                    'auto_start': False,
                    'enable_logging': True,
                    'auto_update_plugins': True
                }
                self._save_config()
        except Exception as e:
            logger.error(f"ConfigManager _load_config Error: {str(e)}")
            # 使用默认配置
            self.config = {
                'plugin_path': self.path_manager.get_path('app_support', 'plugins'),
                'auto_start': False,
                'enable_logging': True,
                'auto_update_plugins': True
            }
    
    def _save_config(self):
        """保存配置到文件"""
        try:
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            logger.error(f"ConfigManager _save_config Error: {str(e)}")
    
    def get_config(self, key: str, default=None):
        """获取配置值"""
        return self.config.get(key, default)
    
    def set_config(self, key: str, value):
        """设置配置值"""
        self.config[key] = value
        self._save_config()
    
    def get_plugin_path(self) -> str:
        """获取插件目录路径"""
        return self.get_config('plugin_path', 
                             self.path_manager.get_path('app_support', 'plugins')) 