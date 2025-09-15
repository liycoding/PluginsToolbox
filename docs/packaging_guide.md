# PluginsToolbox 打包指南

本文档提供了使用 PyInstaller 打包 PluginsToolbox 的详细步骤和注意事项。

## 环境准备

1. 确保已安装 PyInstaller：
```bash
pip install pyinstaller
```

2. 确保所有依赖都已正确安装：
```bash
pip install -r requirements.txt
```

## 应用图标准备

在打包之前，需要准备适当格式的应用图标：

1. macOS (.icns)：
   - 使用 `scripts/create_icns.py` 脚本将图片转换为 .icns 格式
   - 运行：`python scripts/create_icns.py`
   - 生成的图标位于：`app/resources/app_icon.icns`

2. Windows (.ico)：
   - 使用在线工具或图像编辑软件将图片转换为 .ico 格式
   - 保存为：`app/resources/app_icon.ico`

3. Linux (.png)：
   - 直接使用高分辨率的 PNG 图片
   - 保存为：`app/resources/app_icon.png`

## 打包方法

### 使用 spec 文件打包（推荐）

如果项目中已有 `PluginsToolbox.spec` 文件，直接使用以下命令打包：
```bash
pyinstaller PluginsToolbox.spec
```

### 从头打包

#### macOS 打包命令
```bash
pyinstaller --name="PluginsToolbox" \
            --windowed \
            --noconfirm \
            --clean \
            --add-data="plugins:plugins" \
            --add-data="app:app" \
            --hidden-import=PySide6.QtCore \
            --hidden-import=PySide6.QtWidgets \
            --hidden-import=PySide6.QtGui \
            --osx-bundle-identifier="com.liy.pluginstoolbox" \
            --icon="app/resources/app_icon.icns" \
            --codesign-identity="-" \
            main.py
```

macOS 特定参数说明：
- `--osx-bundle-identifier`: 应用的唯一标识符，建议使用反向域名格式
- `--target-arch`: 目标架构，universal2 支持 Intel 和 Apple Silicon
- `--codesign-identity`: 代码签名身份，使用 "-" 表示临时签名

如果需要正式发布，建议：
1. 获取 Apple Developer 证书
2. 使用实际的签名身份替换 "-"
3. 设置合适的应用版本号：`--osx-bundle-identifier-version="1.0.0"`

#### Windows 打包命令
```bash
pyinstaller --name="PluginsToolbox" ^
            --windowed ^
            --noconfirm ^
            --clean ^
            --add-data="plugins;plugins" ^
            --add-data="app;app" ^
            --hidden-import=PySide6.QtCore ^
            --hidden-import=PySide6.QtWidgets ^
            --hidden-import=PySide6.QtGui ^
            main.py
```

#### Linux 打包命令
```bash
pyinstaller --name="PluginsToolbox" \
            --windowed \
            --noconfirm \
            --clean \
            --add-data="plugins:plugins" \
            --add-data="app:app" \
            --hidden-import=PySide6.QtCore \
            --hidden-import=PySide6.QtWidgets \
            --hidden-import=PySide6.QtGui \
            main.py
```

## 打包参数说明

- `--name`: 指定生成的可执行文件名称
- `--windowed`: 使用 GUI 模式运行，不显示控制台窗口（Windows上等同于 --noconsole）
- `--noconfirm`: 覆盖输出目录而不询问
- `--clean`: 在构建之前清理临时文件
- `--add-data`: 添加额外的数据文件，格式为 "源路径:目标路径"（Windows 使用分号分隔）
- `--hidden-import`: 添加隐式导入的模块
- `--debug all`: 生成debug版本，包含所有debug信息（可选）
- `--onefile`: 创建单个可执行文件（不推荐，会增加启动时间）

## 打包后的文件位置

- macOS: `dist/PluginsToolbox.app`
- Windows: `dist/PluginsToolbox/PluginsToolbox.exe`
- Linux: `dist/PluginsToolbox/PluginsToolbox`

## 打包注意事项

1. **依赖管理**
   - 确保所有依赖都已正确安装：`pip install -r requirements.txt`
   - 特别注意 GUI 相关依赖：PySide6 和 shiboken6
   - 如果遇到缺失模块，使用 `--hidden-import` 选项添加

2. **资源文件**
   - 确保所有必需的资源文件都已通过 `--add-data` 选项包含
   - 注意不同操作系统的路径分隔符（Windows使用;，Unix系统使用:）

3. **图标文件**
   - macOS: 使用 .icns 格式
   - Windows: 使用 .ico 格式
   - Linux: 使用 .png 格式

4. **测试**
   - 在打包后务必测试应用程序的所有功能
   - 特别注意文件路径和资源访问相关的功能

## 常见问题解决

1. **找不到模块**
   ```bash
   pyinstaller --hidden-import=模块名 ...
   ```

2. **资源文件访问失败**
   - 确保使用正确的相对路径
   - 使用 `sys._MEIPASS` 获取打包后的资源路径

3. **启动速度慢**
   - 避免使用 `--onefile` 选项
   - 考虑使用 `--noupx` 选项

4. **GUI相关问题**
   - 确保 PySide6 相关模块都已正确导入
   - 检查是否添加了所有必要的 `--hidden-import` 参数

## 版本管理

建议在每次打包发布前：

1. 更新 `requirements.txt`
2. 更新版本号
3. 记录更新日志

## 发布检查清单

- [ ] 所有依赖都已包含
- [ ] 资源文件路径正确
- [ ] 应用图标已设置
- [ ] 基本功能测试通过
- [ ] 文件访问测试通过
- [ ] 清理了不必要的文件
- [ ] 更新版本号和更新日志

## 注意事项

- 确保打包前已经完成所有代码修改和测试
- 建议在干净的虚拟环境中进行打包
- 打包完成后进行完整的功能测试
- 注意处理好文件路径，使用相对路径或资源文件路径 