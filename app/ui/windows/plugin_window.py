import tkinter as tk
from tkinter import ttk
import logging
from app.ui.theme import ThemeManager

logger = logging.getLogger(__name__)

class PluginWindow(tk.Toplevel):
    """插件窗口类"""
    
    def __init__(self, parent, plugin, window_title=None):
        super().__init__(parent)
        
        self.plugin = plugin
        self.title(window_title if window_title else f"插件: {plugin.name}")
        
        # 设置窗口大小
        self.geometry("800x600")
        self.minsize(600, 400)
        
        # 应用主题
        ThemeManager.setup_window(self)
        
        # 禁用最大化按钮
        self.resizable(True, True)
        self.maxsize(self.winfo_screenwidth(), self.winfo_screenheight())
        
        # 移除双击标题栏全屏事件
        self.unbind('<Double-Button-1>')
        
        # 创建主框架
        self.main_frame = ttk.Frame(self, style='Main.TFrame')
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # 检查插件是否实现了 create_frame 方法
        if hasattr(plugin, 'create_frame'):
            # 使用插件的 create_frame 方法创建界面
            plugin_frame = plugin.create_frame(self.main_frame)
            if plugin_frame:
                plugin_frame.pack(fill=tk.BOTH, expand=True)
        else:
            # 如果没有 create_frame 方法，显示默认界面
            self.create_default_view()
        
    def create_default_view(self):
        """创建默认的插件信息视图"""
        # 创建插件信息区域
        info_frame = ttk.LabelFrame(self.main_frame, text="插件信息", padding=(10, 5))
        info_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # 插件基本信息
        ttk.Label(info_frame, text=f"名称: {self.plugin.name}").pack(anchor=tk.W, pady=2)
        ttk.Label(info_frame, text=f"版本: {self.plugin.version}").pack(anchor=tk.W, pady=2)
        ttk.Label(info_frame, text=f"作者: {self.plugin.author}").pack(anchor=tk.W, pady=2)
        ttk.Label(info_frame, text=f"描述: {self.plugin.description}").pack(anchor=tk.W, pady=2)
        
        # 创建插件内容区域
        content_frame = ttk.LabelFrame(self.main_frame, text="插件内容", padding=(10, 5))
        content_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 这里可以添加插件特定的UI元素
        # 示例：创建一个文本区域显示插件输出
        self.output_text = tk.Text(content_frame, wrap=tk.WORD, height=10,
                                font=(ThemeManager.SYSTEM_FONT, 11),
                                bg="white")
        self.output_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(content_frame, orient=tk.VERTICAL, 
                               command=self.output_text.yview,
                               style='TScrollbar')
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.output_text.configure(yscrollcommand=scrollbar.set)
        
        # 创建按钮区域
        button_frame = ttk.Frame(self.main_frame, style='Main.TFrame')
        button_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # 执行按钮
        execute_btn = ttk.Button(button_frame, text="执行插件", 
                              command=self.execute_plugin,
                              style='Primary.TButton')
        execute_btn.pack(side=tk.RIGHT, padx=5)
        
        # 关闭按钮
        close_btn = ttk.Button(button_frame, text="关闭", 
                            command=self.destroy)
        close_btn.pack(side=tk.RIGHT, padx=5)
        
    def execute_plugin(self):
        """执行插件功能"""
        try:
            # 清空输出区域
            if hasattr(self, 'output_text'):
                self.output_text.delete(1.0, tk.END)
            
            # 执行插件
            result = self.plugin.execute()
            
            # 显示执行结果
            if hasattr(self, 'output_text'):
                self.output_text.insert(tk.END, f"执行结果:\n{result}\n")
            logger.info(f"Plugin {self.plugin.name} executed successfully")
            
        except Exception as e:
            error_msg = f"执行失败: {str(e)}\n"
            if hasattr(self, 'output_text'):
                self.output_text.insert(tk.END, error_msg)
            logger.error(f"Failed to execute plugin {self.plugin.name}: {str(e)}") 