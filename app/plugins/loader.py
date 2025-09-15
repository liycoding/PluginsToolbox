import os
import sys
import logging
import importlib.util
from typing import Dict, Any, Optional
from .base import PluginBase

logger = logging.getLogger(__name__)

class PluginLoader:
    """插件加载器，负责扫描、加载和管理插件"""
    
    def __init__(self, plugin_dir: str):
        self.plugin_dir = plugin_dir
        self.loaded_plugins: Dict[str, PluginBase] = {}
        
        # 确保插件目录存在
        os.makedirs(self.plugin_dir, exist_ok=True)
        logger.info(f"PluginLoader init Success: Initialized with directory {self.plugin_dir}")
        
        # 将插件根目录添加到Python路径
        if self.plugin_dir not in sys.path:
            sys.path.append(self.plugin_dir)
            logger.info(f"PluginLoader init Success: Added plugin directory to Python path {self.plugin_dir}")
    
    def load_all_plugins(self) -> Dict[str, PluginBase]:
        """加载所有插件"""
        try:
            logger.info("PluginLoader load_all_plugins Start: Loading all plugins")
            # 遍历插件目录
            for dir_item in os.listdir(self.plugin_dir):
                plugin_path = os.path.join(self.plugin_dir, dir_item)
                logger.info(f"PluginLoader load_all_plugins Info: Checking potential plugin at {plugin_path}")
                
                # 检查是否是目录且包含 __init__.py
                if (os.path.isdir(plugin_path)
                    and not dir_item.startswith('__')
                        and os.path.exists(os.path.join(plugin_path, '__init__.py'))):
                    logger.info(f"PluginLoader load_all_plugins Info: Found valid plugin directory {dir_item}")
                    
                    # 尝试加载插件
                    plugin = self.load_plugin(dir_item)
                    if plugin:
                        logger.info(f"PluginLoader load_all_plugins Success: Loaded plugin {plugin.name} v{plugin.version}")
                        self.loaded_plugins[plugin.name] = plugin
                    else:
                        logger.warning(f"PluginLoader load_all_plugins Failed: Could not load plugin from directory {dir_item}")
            
            logger.info(f"PluginLoader load_all_plugins Complete: Total loaded {len(self.loaded_plugins)} plugins")
            if self.loaded_plugins:
                logger.info(f"PluginLoader load_all_plugins Info: Loaded plugins: {', '.join(self.loaded_plugins.keys())}")
            return self.loaded_plugins
            
        except Exception as e:
            logger.error(f"PluginLoader load_all_plugins Error: {str(e)}", exc_info=True)
            return {}
    
    def load_plugin(self, plugin_package: str) -> Optional[PluginBase]:
        """加载单个插件包"""
        try:
            logger.info(f"PluginLoader load_plugin Start: Loading package {plugin_package}")
            # 尝试导入插件包
            module = importlib.import_module(f"{plugin_package}.{plugin_package}")
            logger.debug(f"PluginLoader load_plugin Success: Imported module {module.__name__}")
            
            # 查找插件类
            plugin_class = None
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                logger.debug(f"PluginLoader load_plugin Info: Checking attribute {attr_name}")
                if (isinstance(attr, type) and 
                    issubclass(attr, PluginBase) and 
                    attr != PluginBase):
                    plugin_class = attr
                    logger.info(f"PluginLoader load_plugin Success: Found plugin class {attr_name}")
                    break
            
            if plugin_class:
                # 创建插件实例
                plugin = plugin_class()
                logger.info(f"PluginLoader load_plugin Success: Created instance {plugin.name}")
                # 初始化插件
                if plugin.initialize():
                    logger.info(f"PluginLoader load_plugin Success: Initialized plugin {plugin.name}")
                    return plugin
                else:
                    logger.error(f"PluginLoader load_plugin Failed: Could not initialize plugin {plugin_package}")
                    return None
            else:
                logger.warning(f"PluginLoader load_plugin Failed: No valid plugin class found in {plugin_package}")
                return None
            
        except Exception as e:
            logger.error(f"PluginLoader load_plugin Error: Failed to load {plugin_package} - {str(e)}", exc_info=True)
            return None
    
    def get_plugin(self, name: str) -> Optional[PluginBase]:
        """获取指定名称的插件"""
        return self.loaded_plugins.get(name)
    
    def get_all_plugins(self) -> Dict[str, PluginBase]:
        """获取所有已加载的插件"""
        return self.loaded_plugins.copy()

    def create_plugin_template(self, plugin_name: str) -> bool:
        """创建新插件模板"""
        try:
            logger.info(f"PluginLoader create_plugin_template Start: Creating template for {plugin_name}")
            # 创建插件目录
            plugin_path = os.path.join(self.plugin_dir, plugin_name)
            os.makedirs(plugin_path, exist_ok=True)
            
            # 创建 __init__.py
            init_path = os.path.join(plugin_path, '__init__.py')
            with open(init_path, 'w') as f:
                f.write('"""插件包初始化文件"""\n')
            logger.debug(f"PluginLoader create_plugin_template Success: Created __init__.py")
            
            # 创建 plugin.py 模板
            plugin_file_path = os.path.join(plugin_path, 'plugin.py')
            with open(plugin_file_path, 'w') as f:
                f.write('''from app.plugins.base import PluginBase

class MyPlugin(PluginBase):
    def __init__(self):
        super().__init__()
        self.name = "示例插件"
        self.version = "1.0.0"
        self.description = "这是一个示例插件"
        self.author = "Your Name"
    
    def initialize(self) -> bool:
        # 初始化代码
        return True
    
    def cleanup(self) -> bool:
        # 清理代码
        return True
    
    def execute(self, *args, **kwargs) -> Any:
        # 插件主要功能代码
        return "插件执行成功！"
''')
            logger.debug(f"PluginLoader create_plugin_template Success: Created plugin.py template")
            
            logger.info(f"PluginLoader create_plugin_template Success: Created plugin template {plugin_name}")
            return True
            
        except Exception as e:
            logger.error(f"PluginLoader create_plugin_template Error: {str(e)}")
            return False 