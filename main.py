#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import traceback
from app.core.application import Application

def main():
    """程序入口"""
    try:
        # 创建并启动应用程序
        app = Application()
        app.startup()
        
        # 创建并运行主窗口
        main_window = app._create_ui()
        main_window.mainloop()
        
    except Exception as e:
        print(f"Fatal error: {str(e)}")
        traceback.print_exc()
        sys.exit(1)
    finally:
        # 确保应用程序正常关闭
        if 'app' in locals():
            app.shutdown()

if __name__ == '__main__':
    main()
