# PluginsToolbox (插件工具箱)

一个基于 PyQt6 的模块化工具箱应用程序。

## 项目结构

```
PluginsToolbox/
├── app/                    # 应用程序主目录
│   ├── core/              # 核心功能模块
│   │   ├── __init__.py
│   │   ├── app_manager.py # 应用程序管理器
│   │   └── config.py      # 配置管理
│   │
│   ├── ui/                # 用户界面模块
│   │   ├── __init__.py
│   │   ├── main_window.py # 主窗口
│   │   ├── settings/      # 设置页面相关
│   │   └── plugin/        # 插件页面相关
│   │
│   └── plugins/           # 插件系统
│       ├── __init__.py
│       ├── base.py        # 插件基类
│       └── loader.py      # 插件加载器
│
├── resources/             # 资源文件
│   ├── icons/            # 图标资源
│   ├── styles/           # 样式表
│   └── config/           # 配置文件
│
├── plugins/              # 实际插件目录
│   └── examples/        # 示例插件
│
├── tests/               # 测试目录
├── requirements.txt     # 项目依赖
├── README.md           # 项目说明
└── main.py             # 程序入口
```

## 功能模块说明

1. 主程序页面 (app/ui/main_window.py)
   - 提供主界面框架
   - 管理插件列表显示
   - 处理基本的用户交互

2. 设置页面 (app/ui/settings/)
   - 应用程序全局设置
   - 插件管理设置
   - 界面主题设置

3. 插件执行页面 (app/ui/plugin/)
   - 插件运行环境
   - 插件界面容器
   - 插件状态管理

## 开发环境要求

- Python 3.8+
- PyQt6
- 其他依赖见 requirements.txt

## 使用说明

1. 安装依赖：
```bash
pip install -r requirements.txt
```

2. 运行程序：
```bash
python main.py
``` 