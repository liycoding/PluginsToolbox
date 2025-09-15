# 打包说明

本目录包含所有与应用打包相关的文件和脚本。

## 目录结构

```
build/
  ├── macos/              # macOS 相关打包文件
  │   ├── build_mac.py    # macOS 打包脚本
  │   ├── spec/           # PyInstaller spec 文件
  │   │   └── mac.spec    # macOS spec 配置
  │   └── hooks/          # PyInstaller 钩子
  │       └── runtime_hook.py  # 运行时钩子
  │
  ├── windows/            # Windows 相关打包文件（预留）
  │   └── README.md       # Windows 打包说明
  │
  └── common/             # 通用打包资源
      └── version.py      # 版本信息管理
```

## macOS 打包说明

### 环境要求

- Python 3.8 或更高版本
- PyInstaller
- macOS 10.13 或更高版本

### 打包步骤

1. 确保所有依赖已安装：
   ```bash
   pip install -r requirements.txt
   ```

2. 运行打包脚本：
   ```bash
   python build/macos/build_mac.py
   ```

3. 打包完成后，可执行文件位于：
   ```
   dist/PluginsToolbox.app
   ```

### 注意事项

- 建议在目标系统的最低版本上进行打包
- 确保 FFmpeg 已正确安装
- 如果需要签名，请修改 spec 文件中的相关配置

## 常见问题

1. 低版本系统兼容性问题
   - 使用 `MACOSX_DEPLOYMENT_TARGET` 设置最低支持版本
   - 使用兼容的 Python 版本
   - 避免使用新版系统特有的 API

2. FFmpeg 相关问题
   - 确保 FFmpeg 在系统路径中
   - 可以考虑打包静态编译的 FFmpeg
   - 检查 FFmpeg 版本兼容性

3. 打包失败处理
   - 检查 PyInstaller 日志
   - 确认所有依赖都已正确安装
   - 验证文件权限设置

## 维护说明

1. 版本更新
   - 更新 `version.py` 中的版本号
   - 更新 spec 文件中的版本信息
   - 更新 README.md 中的相关说明

2. 依赖管理
   - 定期检查并更新依赖版本
   - 测试新版本依赖的兼容性
   - 更新 requirements.txt

3. 系统兼容性
   - 定期在不同系统版本上测试
   - 记录已知的兼容性问题
   - 更新兼容性说明文档 