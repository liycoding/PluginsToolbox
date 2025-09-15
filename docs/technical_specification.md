# ModularToolbox 技术方案文档

## 1. 系统架构设计

### 1.1 整体架构
- **架构模式**: MVC (Model-View-Controller)
  - Model: 插件和配置数据管理
  - View: Tkinter 实现的用户界面
  - Controller: 核心业务逻辑控制器

### 1.2 核心组件
- **应用程序核心** (app_manager.py)
  - 使用单例模式管理应用程序生命周期
  - 负责协调各个子系统的工作
  - 提供全局事件总线（使用 Python 内置的 asyncio）

- **插件系统** (plugin_loader.py)
  - 基于 Python importlib 实现动态加载
  - 使用抽象工厂模式创建插件实例
  - 插件元数据使用装饰器方式注册

- **配置管理** (config_manager.py)
  - 使用 SQLite 存储用户配置和插件数据
  - JSON 格式的配置文件作为默认配置备份
  - 使用观察者模式实现配置变更通知

## 2. 技术实现详解

### 2.1 插件系统实现

#### 2.1.1 动态加载机制
```python
# 示例代码片段
import importlib.util
import sys

def load_plugin(plugin_path):
    try:
        spec = importlib.util.spec_from_file_location("plugin_module", plugin_path)
        module = importlib.util.module_from_spec(spec)
        sys.modules["plugin_module"] = module
        spec.loader.exec_module(module)
        return module
    except Exception as e:
        logging.error(f"Failed to load plugin: {e}")
        return None
```

#### 2.1.2 插件生命周期管理
- **初始化阶段**
  - 验证插件签名
  - 检查依赖关系
  - 加载配置信息

- **运行阶段**
  - 状态监控
  - 资源管理
  - 异常处理

- **卸载阶段**
  - 资源释放
  - 状态保存
  - 清理临时文件

### 2.2 数据存储设计

#### 2.2.1 应用数据目录结构
```
# Windows
%APPDATA%\ModularToolbox\
  ├── config\        # 配置文件
  ├── plugins\       # 插件目录
  ├── data\         # 应用数据
  └── logs\         # 日志文件

# macOS
~/Library/
  ├── Application Support/ModularToolbox/
  │   ├── plugins/  # 插件目录
  │   └── data/    # 应用数据
  ├── Caches/ModularToolbox/
  │   └── temp/    # 临时文件
  └── Preferences/ModularToolbox/
      └── config/  # 配置文件

# Linux
~/.config/modular_toolbox/
  ├── plugins/      # 插件目录
  ├── config/       # 配置文件
  └── data/         # 应用数据
```

#### 2.2.2 路径管理实现
```python
import os
import sys
import platform

class PathManager:
    def __init__(self):
        self.system = platform.system()
        self.app_name = "ModularToolbox"
        
    def get_app_data_dir(self):
        """获取应用数据目录"""
        if self.system == "Darwin":  # macOS
            return os.path.expanduser(f"~/Library/Application Support/{self.app_name}")
        elif self.system == "Windows":
            return os.path.join(os.getenv("APPDATA"), self.app_name)
        else:  # Linux
            return os.path.expanduser(f"~/.config/{self.app_name.lower()}")
    
    def get_cache_dir(self):
        """获取缓存目录"""
        if self.system == "Darwin":
            return os.path.expanduser(f"~/Library/Caches/{self.app_name}")
        elif self.system == "Windows":
            return os.path.join(os.getenv("LOCALAPPDATA"), self.app_name, "Cache")
        else:
            return os.path.expanduser(f"~/.cache/{self.app_name.lower()}")
    
    def get_config_dir(self):
        """获取配置文件目录"""
        if self.system == "Darwin":
            return os.path.expanduser(f"~/Library/Preferences/{self.app_name}")
        elif self.system == "Windows":
            return os.path.join(self.get_app_data_dir(), "Config")
        else:
            return os.path.expanduser(f"~/.config/{self.app_name.lower()}")
    
    def ensure_directories(self):
        """确保所有必要的目录都存在"""
        dirs = [
            self.get_app_data_dir(),
            self.get_cache_dir(),
            self.get_config_dir()
        ]
        for d in dirs:
            os.makedirs(d, exist_ok=True)
```

### 2.3 用户界面实现

#### 2.3.1 Tkinter 界面框架
- 使用 Tkinter 原生控件
- ttk 主题样式支持
- 自定义控件扩展
- 响应式布局管理

#### 2.3.2 插件界面集成
```python
import tkinter as tk
from tkinter import ttk

class PluginContainer(tk.Frame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.plugin_frame = None
    
    def load_plugin_ui(self, plugin):
        if hasattr(plugin, 'get_frame'):
            # 清理现有的插件界面
            if self.plugin_frame:
                self.plugin_frame.destroy()
            
            # 加载新的插件界面
            self.plugin_frame = plugin.get_frame(self)
            self.plugin_frame.pack(fill=tk.BOTH, expand=True)
```

### 2.4 跨平台支持

#### 2.4.1 PyInstaller 打包配置
```python
# pyinstaller 配置文件 (spec)
block_cipher = None
a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('plugins', 'plugins'),
        ('resources', 'resources'),
        ('config', 'config')
    ],
    hiddenimports=[
        'tkinter',
        'tkinter.ttk',
        'tkinter.messagebox',
        'pkg_resources.py2_warn'
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False
)
```

#### 2.4.2 平台特定适配
- **Windows**
  - 注册表配置
  - 快捷方式创建
  - UAC 权限处理

- **macOS**
  - .app 打包
  - 签名和公证
  - Dock 图标支持

- **Linux**
  - .desktop 文件生成
  - 系统托盘支持
  - DBus 集成

### 2.5 安全机制

#### 2.5.1 插件沙箱
- 使用 Python 的 importlib.machinery 实现隔离
- 资源访问限制
- 系统调用监控

#### 2.5.2 数据安全
- 配置文件加密（使用 Fernet）
- 插件签名验证
- 敏感数据保护

### 2.6 日志系统

#### 2.6.1 日志配置
```python
import logging
import logging.handlers

def setup_logging():
    logger = logging.getLogger('ModularToolbox')
    logger.setLevel(logging.INFO)
    
    # 文件处理器
    fh = logging.handlers.RotatingFileHandler(
        'app.log',
        maxBytes=1024*1024,
        backupCount=5
    )
    
    # 控制台处理器
    ch = logging.StreamHandler()
    
    # 格式化
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    fh.setFormatter(formatter)
    ch.setFormatter(formatter)
    
    logger.addHandler(fh)
    logger.addHandler(ch)
```

## 3. 性能优化

### 3.1 启动优化
- 插件懒加载
- 配置缓存
- 资源预加载

### 3.2 运行时优化
- 内存管理
- 线程池
- 事件队列

## 4. 测试策略

### 4.1 单元测试
```python
import unittest

class PluginLoaderTest(unittest.TestCase):
    def setUp(self):
        self.loader = PluginLoader()
    
    def test_load_plugin(self):
        plugin = self.loader.load_plugin("test_plugin.py")
        self.assertIsNotNone(plugin)
        self.assertTrue(hasattr(plugin, 'initialize'))
```

### 4.2 集成测试
- 插件系统测试
- 界面自动化测试
- 数据一致性测试

## 5. 部署方案

### 5.1 安装包制作
- PyInstaller 打包配置
- 依赖管理
- 资源文件处理

### 5.2 自动更新
- 版本检查
- 增量更新
- 回滚机制

## 6. 监控和维护

### 6.1 性能监控
- 资源使用监控
- 插件性能分析
- 错误追踪

### 6.2 日志分析
- 错误模式识别
- 使用情况统计
- 性能瓶颈分析 

class AppDataManager:
    def __init__(self):
        self.app_support_dir = os.path.expanduser("~/Library/Application Support/ModularToolbox")
        self.cache_dir = os.path.expanduser("~/Library/Caches/ModularToolbox")
        self.pref_dir = os.path.expanduser("~/Library/Preferences/ModularToolbox")
        
    def save_user_document(self, doc_name, content):
        """保存用户文档到 Application Support"""
        doc_path = os.path.join(self.app_support_dir, "documents", doc_name)
        with open(doc_path, 'w') as f:
            f.write(content)
    
    def cache_thumbnail(self, image_id, thumbnail_data):
        """缓存图片缩略图到 Caches"""
        thumb_path = os.path.join(self.cache_dir, "thumbnails", f"{image_id}.png")
        with open(thumb_path, 'wb') as f:
            f.write(thumbnail_data)
    
    def save_preferences(self, settings):
        """保存用户设置到 Preferences"""
        pref_path = os.path.join(self.pref_dir, "settings", "general.json")
        with open(pref_path, 'w') as f:
            json.dump(settings, f) 

class Application:
    def __init__(self):
        self.path_manager = PathManager()
        
    def startup(self):
        """应用程序启动入口"""
        # 1. 确保目录结构存在（放在最开始）
        self.path_manager.ensure_directories()
        
        # 2. 其他初始化操作
        self.load_config()
        self.init_plugins()
        self.create_ui() 