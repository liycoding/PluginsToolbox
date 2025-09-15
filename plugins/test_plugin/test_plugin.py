from app.plugins.base import PluginBase
from typing import Dict, Any
import tkinter as tk
from tkinter import ttk, messagebox


class TestPlugin(PluginBase):
    def __init__(self):
        super().__init__()
        self.name = "Test Plugin"
        self.version = "1.0.0"
        self.description = "This is a test plugin"
        self.author = "PluginsToolbox"
        self.window = None

    def initialize(self) -> bool:
        # 初始化代码
        return True

    def cleanup(self) -> bool:
        # 清理代码
        if self.window:
            self.window.destroy()
        return True

    def get_settings(self) -> Dict[str, Any]:
        return {
            "title": "测试插件",
            "width": 400,
            "height": 300
        }

    def execute(self, *args, **kwargs) -> Any:
        # 创建一个简单的窗口
        self.window = tk.Toplevel()
        self.window.title(self.name)
        self.window.geometry("400x300")

        # 创建一些控件
        frame = ttk.Frame(self.window, padding="10")
        frame.pack(fill=tk.BOTH, expand=True)

        # 标题
        title = ttk.Label(frame, text="测试插件界面", font=("Arial", 16))
        title.pack(pady=10)

        # 一些按钮
        btn1 = ttk.Button(frame, text="测试按钮 1", command=lambda: self._show_message("按钮1被点击"))
        btn1.pack(pady=5)

        btn2 = ttk.Button(frame, text="测试按钮 2", command=lambda: self._show_message("按钮2被点击"))
        btn2.pack(pady=5)

        # 文本框
        text = tk.Text(frame, height=5)
        text.pack(pady=10, fill=tk.X)
        text.insert("1.0", "这是一个测试文本框\n可以输入一些内容")

        return "插件窗口已打开"

    def _show_message(self, message: str):
        """显示消息"""
        messagebox.showinfo("消息", message)