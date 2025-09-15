import os
import json
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class ConfigManager:
    """配置管理类"""
    
    def __init__(self):
        self.config_dir = os.path.expanduser("~/.config/modular_toolbox")
        self.config_file = os.path.join(self.config_dir, "config.json")
        self.default_config = {
            "plugin_path": os.path.expanduser("~/.config/plugins"),
            "auto_start": False,
            "enable_logging": True,
            "auto_update_plugins": True,
            "theme": "default"
        }
        self.config = self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """加载配置"""
        try:
            # 确保配置目录存在
            os.makedirs(self.config_dir, exist_ok=True)
            
            # 如果配置文件不存在，创建默认配置
            if not os.path.exists(self.config_file):
                self.save_config(self.default_config)
                return self.default_config.copy()
            
            # 读取配置文件
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            # 确保所有默认配置项都存在
            for key, value in self.default_config.items():
                if key not in config:
                    config[key] = value
            
            return config
            
        except Exception as e:
            logger.error(f"Failed to load config: {str(e)}")
            return self.default_config.copy()
    
    def save_config(self, config: Dict[str, Any]) -> bool:
        """保存配置"""
        try:
            # 确保配置目录存在
            os.makedirs(self.config_dir, exist_ok=True)
            
            # 保存配置文件
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            
            self.config = config
            return True
            
        except Exception as e:
            logger.error(f"Failed to save config: {str(e)}")
            return False
    
    def get_config(self, key: str, default: Any = None) -> Any:
        """获取配置项"""
        return self.config.get(key, default)
    
    def set_config(self, key: str, value: Any) -> bool:
        """设置配置项"""
        try:
            self.config[key] = value
            return self.save_config(self.config)
        except Exception as e:
            logger.error(f"Failed to set config {key}: {str(e)}")
            return False
    
    def get_plugin_path(self) -> str:
        """获取插件目录路径"""
        plugin_path = self.get_config('plugin_path')
        # 确保插件目录存在
        os.makedirs(plugin_path, exist_ok=True)
        return plugin_path 