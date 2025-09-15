import tkinter as tk
from tkinter import ttk, messagebox
import logging
from app.ui.windows.plugin_window import PluginWindow
from app.ui.windows.settings_window import SettingsWindow
from app.ui.theme import ThemeManager

logger = logging.getLogger(__name__)

class MainWindow(tk.Tk):
    """主窗口类"""

    # 类级别的常量
    MIN_WIDTH = 920
    MIN_HEIGHT = 320

    # 颜色常量
    BACKGROUND_COLOR = "#f5f6f7"  # 浅灰背景色
    TOOLBAR_COLOR = "#ffffff"     # 纯白工具栏
    ACCENT_COLOR = "#007AFF"      # 主题色（类似macOS）
    HOVER_COLOR = "#E5F3FF"       # 悬停高亮色
    ALTERNATE_ROW_COLOR = "#f9f9f9"  # 交替行颜色

    def __init__(self, plugin_loader, config_manager):
        super().__init__()

        self.plugin_loader = plugin_loader
        self.config_manager = config_manager
        self.title("模块化工具箱")
        
        # 设置窗口大小和位置
        window_width = self.MIN_WIDTH
        window_height = 600
        
        # 设置窗口位置和大小
        self.geometry(f"{window_width}x{window_height}")
        self.minsize(self.MIN_WIDTH, self.MIN_HEIGHT)
        
        # 应用主题
        ThemeManager.setup()
        ThemeManager.setup_window(self)

        # 创建主框架
        self.main_frame = ttk.Frame(self, style='Main.TFrame')
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # 创建顶部工具栏
        self.create_toolbar()

        # 创建插件列表
        self.create_plugin_list()

    def create_toolbar(self):
        """创建顶部工具栏"""
        toolbar = ttk.Frame(self.main_frame, style='Toolbar.TFrame')
        toolbar.pack(fill=tk.X, padx=0, pady=(0, 10))

        # 左侧标题
        title_label = ttk.Label(toolbar, text="插件列表", style='Toolbar.TLabel')
        title_label.pack(side=tk.LEFT, padx=10, pady=8)

        # 右侧设置按钮
        settings_btn = ttk.Button(toolbar, 
                               text="⚙ 设置",
                               style='Toolbar.TButton',
                               command=self.open_settings)
        settings_btn.pack(side=tk.RIGHT, padx=10, pady=5)

    def open_settings(self):
        """打开设置窗口"""
        settings_window = SettingsWindow(self)
        settings_window.grab_set()  # 设置为模态窗口

    def create_plugin_list(self):
        """创建插件列表区域"""
        # 创建树形视图框架
        tree_frame = ttk.Frame(self.main_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        # 创建树形视图
        columns = ('name', 'version', 'description')
        self.plugin_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', 
                                     selectmode='browse', style='Treeview')

        # 定义列
        self.plugin_tree.heading('name', text='插件名称')
        self.plugin_tree.heading('version', text='版本')
        self.plugin_tree.heading('description', text='描述')

        # 设置列宽
        self.plugin_tree.column('name', width=200, minwidth=150)
        self.plugin_tree.column('version', width=100, minwidth=80)
        self.plugin_tree.column('description', width=400, minwidth=200)

        # 添加垂直滚动条
        v_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.plugin_tree.yview)
        self.plugin_tree.configure(yscrollcommand=v_scrollbar.set)

        # 添加水平滚动条
        h_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL, command=self.plugin_tree.xview)
        self.plugin_tree.configure(xscrollcommand=h_scrollbar.set)

        # 放置树形视图和滚动条
        self.plugin_tree.grid(row=0, column=0, sticky='nsew')
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')

        # 配置grid权重，使树形视图可以扩展
        tree_frame.grid_columnconfigure(0, weight=1)
        tree_frame.grid_rowconfigure(0, weight=1)

        # 用于跟踪双击
        self.last_click_time = 0
        self.last_clicked_item = None
        
        # 绑定事件
        self.plugin_tree.bind('<Button-1>', self.on_tree_click)
        self.plugin_tree.bind('<Motion>', self.on_tree_motion)  # 添加鼠标悬停效果

        # 加载插件列表
        self.load_plugins()

    def on_tree_motion(self, event):
        """处理鼠标悬停事件"""
        item = self.plugin_tree.identify_row(event.y)
        if item:
            self.plugin_tree.tk.call(self.plugin_tree, "tag", "remove", "hover")
            self.plugin_tree.tk.call(self.plugin_tree, "tag", "add", "hover", item)

    def load_plugins(self):
        """加载插件列表"""
        try:
            logger.info("MainWindow load_plugins Start: Loading plugins into tree view")
            # 清空树形视图
            for item in self.plugin_tree.get_children():
                self.plugin_tree.delete(item)
            logger.debug("MainWindow load_plugins Success: Cleared existing items in tree view")

            # 获取所有插件
            plugins = self.plugin_loader.get_all_plugins()
            logger.info(f"MainWindow load_plugins Info: Retrieved {len(plugins)} plugins")
            if plugins:
                logger.debug(f"MainWindow load_plugins Info: Available plugins - {', '.join(plugins.keys())}")

            # 添加到树形视图中，设置交替行颜色
            for i, (plugin_name, plugin) in enumerate(plugins.items()):
                logger.debug(f"MainWindow load_plugins Info: Adding plugin {plugin_name}")
                try:
                    item = self.plugin_tree.insert('', tk.END, values=(
                        plugin.name,
                        plugin.version,
                        plugin.description
                    ))
                    logger.debug(f"MainWindow load_plugins Success: Added plugin {plugin_name}")
                    
                    # 为奇数行设置不同的背景色
                    if i % 2:
                        self.plugin_tree.tag_configure(f'oddrow', background=self.ALTERNATE_ROW_COLOR)
                        self.plugin_tree.item(item, tags=('oddrow',))
                except Exception as e:
                    logger.error(f"MainWindow load_plugins Error: Failed to add plugin {plugin_name} - {str(e)}", exc_info=True)

            # 配置鼠标悬停效果
            self.plugin_tree.tag_configure('hover', background=self.HOVER_COLOR)
            logger.info("MainWindow load_plugins Complete: Finished loading plugins")
            
        except Exception as e:
            logger.error(f"MainWindow load_plugins Error: {str(e)}", exc_info=True)

    def on_tree_click(self, event):
        """处理树形视图的点击事件"""
        try:
            current_time = self.tk.call('clock', 'milliseconds')
            
            # 获取点击的项
            item = self.plugin_tree.identify('item', event.x, event.y)
            if not item:
                logger.debug("MainWindow on_tree_click Info: No item clicked")
                return
                
            logger.debug(f"MainWindow on_tree_click Info: Item clicked {item}")
            
            # 检查是否是双击（两次点击间隔小于500毫秒且点击同一项）
            if (current_time - self.last_click_time < 500 and 
                item == self.last_clicked_item):
                logger.info("MainWindow on_tree_click Info: Double click detected")
                self.handle_plugin_activation(item)
            
            self.last_click_time = current_time
            self.last_clicked_item = item
            
        except Exception as e:
            logger.error(f"MainWindow on_tree_click Error: {str(e)}", exc_info=True)

    def handle_plugin_activation(self, item):
        """处理插件激活"""
        try:
            plugin_values = self.plugin_tree.item(item)['values']
            if not plugin_values:
                logger.warning("MainWindow handle_plugin_activation Warning: No values found for item")
                return
                
            plugin_name = plugin_values[0]
            logger.info(f"MainWindow handle_plugin_activation Start: Activating plugin {plugin_name}")
            
            # 查找并打开插件窗口
            plugins = self.plugin_loader.get_all_plugins()
            logger.debug(f"MainWindow handle_plugin_activation Info: Available plugins - {', '.join(plugins.keys())}")
            
            for plugin in plugins.values():
                if plugin.name == plugin_name:
                    logger.info(f"MainWindow handle_plugin_activation Success: Creating window for {plugin_name}")
                    # 创建并显示插件窗口
                    PluginWindow(self, plugin)
                    break
            else:
                logger.warning(f"MainWindow handle_plugin_activation Failed: Plugin {plugin_name} not found")
                
        except Exception as e:
            logger.error(f"MainWindow handle_plugin_activation Error: {str(e)}", exc_info=True)

    def update_plugin_path(self, new_path: str):
        """更新插件目录路径"""
        try:
            # 保存新的插件路径到配置
            self.config_manager.set_config('plugin_path', new_path)
            logger.info(f"MainWindow update_plugin_path Success: Updated path to {new_path}")
            
            # 提示用户需要重启应用
            tk.messagebox.showinfo(
                "设置已更新",
                "插件目录路径已更新。\n需要重启应用才能生效。"
            )
        except Exception as e:
            logger.error(f"MainWindow update_plugin_path Error: {str(e)}", exc_info=True) 