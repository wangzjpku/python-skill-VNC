# VNC 测试环境

本目录包含 VNC + KiCad GUI 自动化测试的所有相关文件。

## 目录结构

```
start-vnc-test/
├── scripts/          # 安装和启动脚本
│   ├── install-docker.bat           # Docker 安装脚本
│   ├── install-tightvnc.bat         # TightVNC 安装脚本
│   ├── setup-docker-vnc.bat         # Docker VNC 环境配置
│   ├── setup-windows-vnc.bat        # Windows VNC 配置
│   ├── start-vnc.bat                # 启动 VNC (旧版)
│   ├── start-vnc-env.bat            # 启动 VNC 环境
│   ├── start-vnc-user-mode.bat      # 用户模式启动
│   └── start-windows-vnc-env.bat    # Windows VNC 环境启动
│
├── tests/            # Python 测试脚本
│   ├── test-gui-automation.py       # GUI 自动化测试
│   ├── test-kicad-automation.py     # KiCad 自动化测试
│   ├── test-kicad-full.py           # KiCad 完整测试
│   ├── test-kicad-simple.py         # KiCad 简化测试 ⭐推荐
│   ├── test-vnc-automation.py       # VNC 自动化测试
│   └── test-vnc-simple.py           # VNC 简化测试
│
├── docs/             # 文档
│   ├── WINDOWS-VNC-GUIDE.md         # Windows VNC 指南
│   ├── setup-rdp-vnc.md             # RDP 方案说明
│   └── vnc-test-prompt.md           # 测试提示
│
├── screenshots/      # 截图文件
│   ├── gui-test-*.png               # GUI 测试截图
│   ├── linux-*.png                  # Linux 测试截图
│   ├── novnc-*.png                  # noVNC 截图
│   └── vnc-desktop.png              # VNC 桌面截图
│
└── results/          # 测试结果
    └── kicad_quick_*/               # KiCad 测试输出目录
```

## 快速开始

### 1. 安装 VNC 环境（如未安装）
```batch
scripts\install-tightvnc.bat
```

### 2. 启动 VNC 环境
```batch
scripts\start-vnc-env.bat
```

### 3. 运行测试
```batch
# 推荐：KiCad 简化测试
cd tests
python test-kicad-simple.py

# 完整 KiCad 测试
python test-kicad-full.py

# GUI 自动化测试
python test-gui-automation.py
```

## 使用说明

### 方案对比

| 方案 | 适用场景 | 文件 |
|------|----------|------|
| VNC + Docker | 需要 Linux 环境 | setup-docker-vnc.bat |
| VNC + Windows | Windows GUI 测试 | setup-windows-vnc.bat |
| PyAutoGUI | 推荐！直接控制 Windows | test-kicad-simple.py |

### 推荐工作流

1. **首选方案**: 使用 PyAutoGUI 直接控制 Windows
   - 无需安装 VNC
   - 运行 `tests\test-kicad-simple.py`

2. **备选方案**: 使用 VNC 远程控制
   - 安装 TightVNC
   - 启动 `scripts\start-vnc-env.bat`
   - 浏览器访问 `http://localhost:6080`

## 注意事项

- 所有脚本请在 Windows 环境下运行
- 部分脚本需要管理员权限
- 测试脚本会自动截图保存到 `results/` 目录
- 安全提示: 将鼠标移动到屏幕四角可中断自动化测试

## 依赖安装

```batch
pip install pyautogui pillow
```

## 更多信息

查看 `docs/` 目录中的文档了解详细配置和使用方法。
