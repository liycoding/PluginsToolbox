import tkinter as tk
from tkinter import ttk
import tkinter.font as tkfont

class ThemeManager:
    """主题管理器类，用于管理全局UI样式"""

    # 颜色常量
    BACKGROUND_COLOR = "#f5f6f7"      # 浅灰背景色
    TOOLBAR_COLOR = "#ffffff"         # 纯白工具栏
    ACCENT_COLOR = "#007AFF"          # 主题色（类似macOS）
    HOVER_COLOR = "#E5F3FF"           # 悬停高亮色
    ALTERNATE_ROW_COLOR = "#f9f9f9"   # 交替行颜色
    BORDER_COLOR = "#e1e1e1"          # 边框颜色
    BUTTON_COLOR = "#ffffff"          # 按钮背景色
    BUTTON_HOVER_COLOR = "#f5f5f5"    # 按钮悬停色
    BUTTON_PRESSED_COLOR = "#e5e5e5"  # 按钮按下色
    PRIMARY_BUTTON_COLOR = "#007AFF"  # 主要按钮颜色
    PRIMARY_BUTTON_HOVER = "#0063cc"  # 主要按钮悬停色
    PRIMARY_BUTTON_PRESSED = "#004c99" # 主要按钮按下色
    
    # 字体常量
    @classmethod
    def _get_system_fonts(cls):
        """获取系统字体"""
        available_fonts = tkfont.families()
        cls.SYSTEM_FONT = "SF Pro Text" if "SF Pro Text" in available_fonts else "Arial"
        cls.SYSTEM_FONT_DISPLAY = "SF Pro Display" if "SF Pro Display" in available_fonts else "Arial"

    @classmethod
    def setup(cls):
        """设置全局主题样式"""
        # 初始化字体
        cls._get_system_fonts()
        
        style = ttk.Style()
        style.theme_use('default')

        # 主框架样式
        style.configure('Main.TFrame', background=cls.BACKGROUND_COLOR)
        
        # 工具栏框架样式
        style.configure('Toolbar.TFrame', background=cls.TOOLBAR_COLOR)
        
        # 工具栏标签样式
        style.configure('Toolbar.TLabel',
                      background=cls.TOOLBAR_COLOR,
                      font=(cls.SYSTEM_FONT_DISPLAY, 14, 'bold'))
        
        # Notebook（标签页）样式
        style.configure('TNotebook',
                      background=cls.BACKGROUND_COLOR,
                      borderwidth=0)
        style.configure('TNotebook.Tab',
                      font=(cls.SYSTEM_FONT, 11),
                      padding=(15, 5),
                      background=cls.BACKGROUND_COLOR,
                      borderwidth=0)
        style.map('TNotebook.Tab',
                background=[('selected', cls.TOOLBAR_COLOR),
                          ('active', cls.HOVER_COLOR)],
                expand=[('selected', (0, 0, 0, 0))])
        
        # 移除Notebook的边框
        style.layout('TNotebook', [('TNotebook.client', {'sticky': 'nswe'})])
        style.layout('TNotebook.Tab', [
            ('TNotebook.tab', {
                'sticky': 'nswe',
                'children': [
                    ('TNotebook.padding', {
                        'side': 'top',
                        'sticky': 'nswe',
                        'children': [
                            ('TNotebook.label', {'side': 'top', 'sticky': ''})
                        ]
                    })
                ]
            })
        ])

        # 下拉框样式
        style.configure('TCombobox',
                      font=(cls.SYSTEM_FONT, 11),
                      background=cls.TOOLBAR_COLOR,
                      arrowsize=15,
                      padding=(5, 2))
        style.map('TCombobox',
                fieldbackground=[('readonly', cls.TOOLBAR_COLOR)],
                selectbackground=[('readonly', cls.TOOLBAR_COLOR)],
                selectforeground=[('readonly', 'black')])
        
        # 设置按钮样式
        style.configure('Toolbar.TButton',
                      font=(cls.SYSTEM_FONT, 11),
                      background=cls.BUTTON_COLOR,
                      padding=(10, 5))
        style.map('Toolbar.TButton',
                background=[('active', cls.BUTTON_HOVER_COLOR),
                          ('pressed', cls.BUTTON_PRESSED_COLOR)],
                relief=[('pressed', 'sunken')])
        
        # 普通按钮样式
        style.configure('TButton',
                      font=(cls.SYSTEM_FONT, 11),
                      background=cls.BUTTON_COLOR,
                      padding=(10, 5))
        style.map('TButton',
                background=[('active', cls.BUTTON_HOVER_COLOR),
                          ('pressed', cls.BUTTON_PRESSED_COLOR)],
                relief=[('pressed', 'sunken')])

        # 主要按钮样式（比如保存、执行等重要操作）
        style.configure('Primary.TButton',
                      font=(cls.SYSTEM_FONT, 11, 'bold'),
                      background=cls.PRIMARY_BUTTON_COLOR,
                      foreground='white',
                      padding=(10, 5))
        style.map('Primary.TButton',
                background=[('active', cls.PRIMARY_BUTTON_HOVER),
                          ('pressed', cls.PRIMARY_BUTTON_PRESSED)],
                foreground=[('active', 'white'),
                          ('pressed', 'white')],
                relief=[('pressed', 'sunken')])

        # 标签样式
        style.configure('TLabel',
                      font=(cls.SYSTEM_FONT, 11))
        
        # 标签框样式
        style.configure('TLabelframe',
                      background=cls.BACKGROUND_COLOR)
        style.configure('TLabelframe.Label',
                      font=(cls.SYSTEM_FONT, 11, 'bold'),
                      background=cls.BACKGROUND_COLOR)
        
        # 复选框样式
        style.configure('TCheckbutton',
                      font=(cls.SYSTEM_FONT, 11),
                      background=cls.BACKGROUND_COLOR)
        
        # 输入框样式
        style.configure('TEntry',
                      font=(cls.SYSTEM_FONT, 11),
                      padding=(5, 2))
        
        # 滚动条样式
        style.configure('TScrollbar',
                      background=cls.BACKGROUND_COLOR,
                      borderwidth=0,
                      arrowsize=14)
        style.map('TScrollbar',
                background=[('active', cls.BUTTON_HOVER_COLOR),
                          ('pressed', cls.BUTTON_PRESSED_COLOR)],
                relief=[('active', 'flat'),
                       ('pressed', 'flat')])
        
        # Treeview样式
        style.configure("Treeview",
                      background="white",
                      foreground="black",
                      rowheight=30,
                      fieldbackground="white",
                      font=(cls.SYSTEM_FONT, 11))
        
        style.configure("Treeview.Heading",
                      background=cls.TOOLBAR_COLOR,
                      foreground="black",
                      relief="flat",
                      font=(cls.SYSTEM_FONT, 11, 'bold'))
        
        # 配置选中项的样式
        style.map('Treeview',
                background=[('selected', cls.ACCENT_COLOR)],
                foreground=[('selected', 'white')])
        
        # 移除Treeview的边框
        style.layout("Treeview", [('Treeview.treearea', {'sticky': 'nswe'})])

    @classmethod
    def setup_window(cls, window):
        """设置窗口的基本样式"""
        window.configure(bg=cls.BACKGROUND_COLOR)
        
        # 使用after确保在所有组件加载完成后再居中窗口
        def center_window():
            window.update_idletasks()
            width = window.winfo_width()
            height = window.winfo_height()
            x = (window.winfo_screenwidth() // 2) - (width // 2)
            y = (window.winfo_screenheight() // 2) - (height // 2)
            window.geometry(f'+{x}+{y}')
            
        window.after(10, center_window)  # 10ms后执行居中操作 