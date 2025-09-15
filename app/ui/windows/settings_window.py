import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import logging
import os
from pathlib import Path
from app.ui.theme import ThemeManager

logger = logging.getLogger(__name__)

class SettingsWindow(tk.Toplevel):
    """设置窗口类"""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        self.parent = parent
        self.title("设置")
        
        # 获取配置管理器
        self.config_manager = self.parent.config_manager
        
        # 初始化配置
        self.default_plugin_path = os.path.expanduser("~/.config/plugins")
        self.current_plugin_path = self.config_manager.get_plugin_path()
        
        # 确保默认插件目录存在
        os.makedirs(self.default_plugin_path, exist_ok=True)
        
        # 设置窗口大小
        self.geometry("600x400")
        self.minsize(500, 300)
        
        # 应用主题
        ThemeManager.setup_window(self)
        
        # 创建主框架
        self.main_frame = ttk.Frame(self, style='Main.TFrame')
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # 创建设置选项卡
        self.create_settings_tabs()
        
        # 创建底部按钮
        self.create_bottom_buttons()
        
    def create_bottom_buttons(self):
        """创建底部按钮区域"""
        button_frame = ttk.Frame(self, style='Main.TFrame')
        button_frame.pack(fill=tk.X, padx=15, pady=(0, 15))
        
        # 保存按钮
        save_btn = ttk.Button(button_frame, text="保存", 
                           command=self.save_settings,
                           style='Primary.TButton')
        save_btn.pack(side=tk.RIGHT, padx=5)
        
        # 取消按钮
        cancel_btn = ttk.Button(button_frame, text="取消", 
                             command=self.destroy)
        cancel_btn.pack(side=tk.RIGHT, padx=5)

    def create_settings_tabs(self):
        """创建设置选项卡"""
        # 创建选项卡控件
        notebook = ttk.Notebook(self.main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # 常规设置选项卡
        general_frame = ttk.Frame(notebook, style='Main.TFrame')
        notebook.add(general_frame, text="常规设置")
        self.create_general_settings(general_frame)
        
        # 插件设置选项卡
        plugins_frame = ttk.Frame(notebook, style='Main.TFrame')
        notebook.add(plugins_frame, text="插件设置")
        self.create_plugin_settings(plugins_frame)
        
        # 主题设置选项卡
        theme_frame = ttk.Frame(notebook, style='Main.TFrame')
        notebook.add(theme_frame, text="主题设置")
        self.create_theme_settings(theme_frame)
        
    def create_general_settings(self, parent):
        """创建常规设置页面"""
        # 创建设置项
        settings_frame = ttk.LabelFrame(parent, text="基本设置", padding=(10, 5))
        settings_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # 自启动设置
        self.auto_start_var = tk.BooleanVar(value=self.config_manager.get_config('auto_start', False))
        autostart = ttk.Checkbutton(settings_frame, text="开机自启动",
                                  variable=self.auto_start_var)
        autostart.pack(anchor=tk.W, pady=2)
        
        # 开启日志
        self.enable_logging_var = tk.BooleanVar(value=self.config_manager.get_config('enable_logging', True))
        enable_logging = ttk.Checkbutton(settings_frame, text="启用日志记录",
                                       variable=self.enable_logging_var)
        enable_logging.pack(anchor=tk.W, pady=2)
        
    def create_plugin_settings(self, parent):
        """创建插件设置页面"""
        # 插件管理设置
        settings_frame = ttk.LabelFrame(parent, text="插件管理", padding=(10, 5))
        settings_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # 自动检查更新
        self.auto_update_var = tk.BooleanVar(value=self.config_manager.get_config('auto_update_plugins', True))
        auto_update = ttk.Checkbutton(settings_frame, text="自动检查插件更新",
                                    variable=self.auto_update_var)
        auto_update.pack(anchor=tk.W, pady=2)
        
        # 插件目录设置
        dir_frame = ttk.Frame(settings_frame)
        dir_frame.pack(fill=tk.X, pady=2)
        
        ttk.Label(dir_frame, text="插件目录:").pack(side=tk.LEFT)
        
        # 插件路径输入框
        self.plugin_path_var = tk.StringVar(value=self.current_plugin_path)
        self.plugin_path_entry = ttk.Entry(dir_frame, textvariable=self.plugin_path_var)
        self.plugin_path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 5))
        
        # 浏览按钮
        browse_btn = ttk.Button(dir_frame, text="浏览", 
                             command=self.browse_plugin_path,
                             style='Toolbar.TButton')
        browse_btn.pack(side=tk.LEFT)
        
        # 重置按钮
        reset_btn = ttk.Button(dir_frame, text="重置", 
                            command=self.reset_plugin_path,
                            style='Toolbar.TButton')
        reset_btn.pack(side=tk.LEFT, padx=(5, 0))
        
        # 添加说明文本
        ttk.Label(settings_frame, 
                 text="注意：更改插件目录后需要重启应用才能生效",
                 foreground="gray").pack(anchor=tk.W, pady=(5, 2))

    def browse_plugin_path(self):
        """浏览选择插件目录"""
        path = filedialog.askdirectory(
            initialdir=self.plugin_path_var.get(),
            title="选择插件目录"
        )
        if path:
            self.plugin_path_var.set(path)

    def reset_plugin_path(self):
        """重置插件目录为默认值"""
        self.plugin_path_var.set(self.default_plugin_path)

    def save_settings(self):
        """保存设置"""
        try:
            # 获取新的插件路径
            new_plugin_path = self.plugin_path_var.get()
            
            # 确保插件目录存在
            os.makedirs(new_plugin_path, exist_ok=True)
            
            # 保存所有设置
            self.config_manager.set_config('plugin_path', new_plugin_path)
            self.config_manager.set_config('auto_start', self.auto_start_var.get())
            self.config_manager.set_config('enable_logging', self.enable_logging_var.get())
            self.config_manager.set_config('auto_update_plugins', self.auto_update_var.get())
            
            # 更新主窗口的插件路径
            self.parent.update_plugin_path(new_plugin_path)
            
            logger.info(f"Settings saved successfully. Plugin path: {new_plugin_path}")
            self.destroy()
            
        except Exception as e:
            logger.error(f"Failed to save settings: {str(e)}")
            messagebox.showerror("错误", f"保存设置失败：{str(e)}")

    def create_theme_settings(self, parent):
        """创建主题设置页面"""
        # 主题设置
        settings_frame = ttk.LabelFrame(parent, text="主题设置", padding=(10, 5))
        settings_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # 主题选择
        theme_frame = ttk.Frame(settings_frame)
        theme_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(theme_frame, text="主题:").pack(side=tk.LEFT, padx=(5, 10))
        
        # 主题下拉框
        self.theme_var = tk.StringVar(value=self.config_manager.get_config('theme', 'default'))
        theme_combo = ttk.Combobox(theme_frame, 
                                textvariable=self.theme_var,
                                values=["默认主题", "暗色主题", "浅色主题"],
                                state='readonly',  # 设置为只读
                                width=20)
        theme_combo.pack(side=tk.LEFT, padx=5)
        
        # 添加主题预览区域
        preview_frame = ttk.LabelFrame(settings_frame, text="主题预览", padding=(10, 5))
        preview_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=10)
        
        # 这里可以添加主题预览的内容
        preview_text = "主题预览内容将在这里显示"
        preview_label = ttk.Label(preview_frame, text=preview_text)
        preview_label.pack(pady=20) 