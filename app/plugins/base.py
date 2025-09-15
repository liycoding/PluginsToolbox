from abc import ABC, abstractmethod
from typing import Dict, Any

class PluginBase(ABC):
    """插件基类，所有插件都应该继承这个类"""
    
    def __init__(self):
        self.name: str = ""  # 插件名称
        self.version: str = "1.0.0"  # 插件版本
        self.description: str = ""  # 插件描述
        self.author: str = ""  # 插件作者
        
    @abstractmethod
    def initialize(self) -> bool:
        """初始化插件"""
        pass
        
    @abstractmethod
    def cleanup(self) -> bool:
        """清理插件资源"""
        pass
    
    @abstractmethod
    def get_settings(self) -> Dict[str, Any]:
        """获取插件设置"""
        pass
    
    @abstractmethod
    def execute(self, *args, **kwargs) -> Any:
        """执行插件功能"""
        pass 