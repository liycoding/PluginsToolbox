import logging
import tkinter as tk
from tkinter import ttk
from typing import Optional
from .path_manager import PathManager
from ..plugins.loader import PluginLoader
from ..ui.windows.main_window import MainWindow
import os

logger = logging.getLogger(__name__)

class Application:
    _instance: Optional['Application'] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, '_initialized'):
            self._initialized = True
            self.path_manager = PathManager()
            self._setup_logging()
            self.main_window = None
            self.plugin_loader = None
            self.config_manager = None  # 将在 _load_config 中初始化
    
    def _setup_logging(self) -> None:
        """设置日志系统"""
        log_path = self.path_manager.get_path('logs', 'app', 'app.log')
        
        # 配置日志格式
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # 文件处理器
        file_handler = logging.FileHandler(log_path)
        file_handler.setFormatter(formatter)
        
        # 控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        
        # 配置根日志记录器
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.INFO)
        root_logger.addHandler(file_handler)
        root_logger.addHandler(console_handler)
    
    def startup(self) -> None:
        """应用程序启动入口"""
        try:
            logger.info("Application startup Start: Starting application")
            
            # 1. 确保目录结构存在
            logger.info("Application startup Info: Initializing directory structure")
            self.path_manager.ensure_directories()
            
            # 2. 加载配置
            logger.info("Application startup Info: Loading configuration")
            self._load_config()
            
            # 3. 初始化插件系统
            logger.info("Application startup Info: Initializing plugin system")
            self._init_plugins()
            
            logger.info("Application startup Success: Application started")
            
        except Exception as e:
            logger.error(f"Application startup Error: {str(e)}")
            raise
    
    def _load_config(self) -> None:
        """加载应用程序配置"""
        try:
            from .config_manager import ConfigManager
            self.config_manager = ConfigManager(self.path_manager)
            logger.info("Application _load_config Success: Configuration manager initialized")
        except Exception as e:
            logger.error(f"Application _load_config Error: {str(e)}")
            raise
    
    def _init_plugins(self) -> None:
        """初始化插件系统"""
        try:
            logger.info("Application init_plugins Start: Initializing plugin system")
            
            # 获取插件目录
            plugin_dir = self.path_manager.get_path('app_support', 'plugins')
            logger.info(f"Application init_plugins Info: Using plugin directory {plugin_dir}")
            
            # 初始化插件加载器
            self.plugin_loader = PluginLoader(plugin_dir)
            logger.info("Application init_plugins Success: Plugin loader initialized")
            
            # 加载所有插件
            loaded_plugins = self.plugin_loader.load_all_plugins()
            
            # 输出加载结果
            logger.info(f"Application init_plugins Complete: Loaded {len(loaded_plugins)} plugins")
            if loaded_plugins:
                logger.info("Application init_plugins Info: Successfully loaded plugins:")
                for name, plugin in loaded_plugins.items():
                    logger.info(f"Application init_plugins Info: Plugin {name}:")
                    logger.info(f"Application init_plugins Info: - Version: {plugin.version}")
                    logger.info(f"Application init_plugins Info: - Author: {plugin.author}")
                    logger.info(f"Application init_plugins Info: - Description: {plugin.description}")
            else:
                logger.warning("Application init_plugins Warning: No plugins were loaded")
                
        except Exception as e:
            logger.error(f"Application init_plugins Error: {str(e)}", exc_info=True)
            raise
    
    def _create_ui(self) -> tk.Tk:
        """创建用户界面"""
        try:
            logger.info("Application create_ui Start: Creating main window")
            
            # 创建主窗口
            self.main_window = MainWindow(self.plugin_loader, self.config_manager)
            logger.info("Application create_ui Success: Main window created")
            
            # 刷新插件列表
            self.main_window.load_plugins()
            logger.info("Application create_ui Info: Plugin list refreshed")
            
            logger.info("Application create_ui Complete: UI creation finished")
            return self.main_window
            
        except Exception as e:
            logger.error(f"Application create_ui Error: {str(e)}", exc_info=True)
            raise
    
    def _create_new_plugin(self) -> None:
        """创建新插件"""
        try:
            logger.info("Application create_new_plugin Start: Creating new plugin")
            # 创建输入对话框
            from tkinter import simpledialog
            plugin_name = simpledialog.askstring("创建新插件", 
                                               "请输入插件名称：\n(只能包含字母、数字和下划线)",
                                               parent=self.main_window)
            
            if plugin_name:
                # 验证插件名称
                if not plugin_name.isidentifier():
                    from tkinter import messagebox
                    logger.warning(f"Application create_new_plugin Warning: Invalid plugin name {plugin_name}")
                    messagebox.showerror("错误", "插件名称无效！只能包含字母、数字和下划线。")
                    return
                
                # 创建插件模板
                if self.plugin_loader.create_plugin_template(plugin_name):
                    logger.info(f"Application create_new_plugin Success: Created plugin {plugin_name}")
                    messagebox.showinfo("成功", 
                        f"插件模板已创建：\n{os.path.join(self.plugin_loader.plugin_dir, plugin_name)}")
                else:
                    logger.error(f"Application create_new_plugin Failed: Could not create plugin {plugin_name}")
                    messagebox.showerror("错误", "创建插件模板失败！")
                    
        except Exception as e:
            logger.error(f"Application create_new_plugin Error: {str(e)}")
            messagebox.showerror("错误", f"创建插件时发生错误：{str(e)}")
    
    def _show_plugin(self, plugin) -> None:
        """显示插件界面"""
        try:
            # 创建新窗口显示插件
            plugin_window = tk.Toplevel(self.main_window)
            plugin_window.title(f"插件: {plugin.name}")
            plugin_window.geometry("600x400")
            
            # 显示插件信息
            info_frame = ttk.Frame(plugin_window, padding="10")
            info_frame.pack(fill=tk.X)
            
            ttk.Label(info_frame, text=f"名称: {plugin.name}").pack(anchor=tk.W)
            ttk.Label(info_frame, text=f"版本: {plugin.version}").pack(anchor=tk.W)
            ttk.Label(info_frame, text=f"作者: {plugin.author}").pack(anchor=tk.W)
            ttk.Label(info_frame, text=f"描述: {plugin.description}").pack(anchor=tk.W)
            
            # 添加插件的执行按钮
            ttk.Button(info_frame, text="执行插件", 
                      command=lambda: self._execute_plugin(plugin)).pack(pady=10)
            
        except Exception as e:
            logger.error(f"Error showing plugin window: {str(e)}")
    
    def _execute_plugin(self, plugin) -> None:
        """执行插件"""
        try:
            result = plugin.execute()
            logger.info(f"Plugin {plugin.name} executed with result: {result}")
        except Exception as e:
            logger.error(f"Error executing plugin {plugin.name}: {str(e)}")
    
    def shutdown(self) -> None:
        """应用程序关闭"""
        try:
            logger.info("Application shutdown Start: Shutting down application")
            if self.main_window:
                self.main_window.quit()
            logger.info("Application shutdown Success: Application shutdown complete")
            
        except Exception as e:
            logger.error(f"Application shutdown Error: {str(e)}")
            raise 