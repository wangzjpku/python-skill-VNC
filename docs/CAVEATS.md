# 注意事项与安全警告

⚠️ **使用本文档中的工具前，请仔细阅读以下注意事项**

---

## 安全警告

### 🔴 密码安全

**永远不要：**
- ❌ 在代码中硬编码真实密码
- ❌ 使用简单密码如 "password", "123456"
- ❌ 在公共仓库提交包含密码的配置
- ❌ 将 VNC 暴露到公网而不设置密码

**正确做法：**
- ✅ 使用环境变量存储密码
```python
import os
password = os.getenv("VNC_PASSWORD", "default_password")
```

- ✅ 使用复杂密码
```bash
# 生成随机密码
openssl rand -base64 32
```

- ✅ 使用 .env 文件（不要提交到 Git）
```bash
# .env 文件
VNC_PASSWORD=your_secure_password_here
VNC_HOST=localhost
```

```python
from dotenv import load_dotenv
load_dotenv()
password = os.getenv("VNC_PASSWORD")
```

### 🔴 网络安全

**危险配置：**
```bash
# ⚠️ 危险：暴露到公网
docker run -p 0.0.0.0:5900:5900 -p 0.0.0.0:6080:6080 ...

# ⚠️ 危险：没有密码保护
docker run -e VNC_PW= ...
```

**安全配置：**
```bash
# ✅ 安全：仅本地访问
docker run -p 127.0.0.1:5900:5900 -p 127.0.0.1:6080:6080 \
    -e VNC_PW=$(openssl rand -base64 32) \
    ...

# ✅ 或使用防火墙限制访问
sudo ufw allow from 192.168.1.0/24 to any port 5900
```

### 🔴 访问控制

**生产环境必须：**
1. 使用 VPN 访问 VNC
2. 配置防火墙规则
3. 启用 SSL/TLS 加密
4. 定期更换密码
5. 记录访问日志

---

## 法律与合规

### 使用范围

**允许使用：**
- ✅ 自动化测试自己的应用程序
- ✅ 自动化管理自己的服务器
- ✅ 学习和研究目的
- ✅ 开源项目贡献

**禁止使用：**
- ❌ 未经授权访问他人计算机
- ❌ 自动化操作银行或金融应用
- ❌ 绕过安全机制或验证码
- ❌ 进行任何违法活动
- ❌ 用于网络攻击或入侵

### 责任声明

**作者和贡献者不对以下情况负责：**
1. 因使用本工具造成的任何损失
2. 因配置错误导致的安全问题
3. 违反当地法律法规的行为
4. 第三方应用的损坏或数据丢失

**使用者责任：**
1. 确保有合法权限操作目标系统
2. 遵守当地法律法规
3. 妥善保管访问凭据
4. 承担使用风险

---

## 技术限制

### 已知问题

#### 1. 分辨率限制

**问题：** 高分辨率（4K+）可能导致性能问题

**建议：**
```bash
# 使用适中的分辨率
docker run -e VNC_RESOLUTION=1280x800 ...
```

#### 2. 网络依赖

**问题：** VNC 操作依赖网络质量

**影响：**
- 网络延迟会导致操作卡顿
- 断网会导致操作失败
- 不适合低带宽环境

#### 3. 浏览器兼容性

**支持的浏览器：**
- ✅ Chromium/Chrome（推荐）
- ⚠️ Firefox（基本支持）
- ❌ Safari（不支持）
- ❌ IE/Edge Legacy（不支持）

#### 4. 操作系统兼容性

**已测试：**
- ✅ Windows 10/11 + Docker Desktop
- ✅ Ubuntu 20.04/22.04
- ⚠️ macOS（理论支持，未充分测试）

**注意：** Windows 7 和旧版 Linux 可能不支持

#### 5. 应用兼容性

**完美支持：**
- ✅ 标准 GUI 应用（记事本、计算器等）
- ✅ 基于 Qt/GTK 的应用
- ✅ 浏览器应用

**有限支持：**
- ⚠️ 3D 游戏（性能问题）
- ⚠️ 视频播放（帧率低）
- ⚠️ 音频应用（无音频传输）

**不支持：**
- ❌ DirectX/OpenGL 独占模式应用
- ❌ 需要硬件加密狗的应用
- ❌ UAC 提升权限的对话框（Windows）

---

## 性能注意事项

### 资源占用

**最低要求：**
- CPU: 2 核心
- 内存: 4GB RAM
- 磁盘: 1GB 可用空间
- 网络: 10Mbps

**推荐配置：**
- CPU: 4 核心+
- 内存: 8GB RAM+
- 磁盘: SSD 10GB+
- 网络: 100Mbps+

### 性能优化

**避免：**
- ❌ 同时运行多个 VNC 会话
- ❌ 频繁截图（每秒多次）
- ❌ 超高分辨率（2560x1440+）
- ❌ 长时间运行的无头会话

**优化：**
- ✅ 使用无头模式节省资源
- ✅ 批量操作而非单步
- ✅ 适当的等待时间
- ✅ 定期重启 VNC 容器

---

## 数据安全

### 截图数据

**截图可能包含敏感信息：**
- 个人信息
- 密码（如果在输入框）
- 商业机密
- 系统配置

**建议：**
```python
# 1. 定期清理截图
import shutil
from pathlib import Path

def cleanup_screenshots(days=7):
    """清理旧截图"""
    cutoff = time.time() - (days * 86400)
    for f in Path("screenshots").glob("*.png"):
        if f.stat().st_mtime < cutoff:
            f.unlink()

# 2. 安全的截图保存
import hashlib

def save_screenshot_secure(data: bytes):
    """安全保存截图"""
    # 使用哈希命名，避免信息泄露
    name = hashlib.sha256(data).hexdigest()[:16]
    path = f"screenshots/{name}.png"
    Path(path).write_bytes(data)
    return path
```

### 日志数据

**日志可能包含：**
- 操作时间戳
- 应用名称
- 坐标信息
- 错误堆栈

**建议：**
- 定期轮转日志文件
- 敏感信息脱敏
- 设置日志级别

---

## 最佳安全实践

### 1. 隔离环境

```bash
# 使用 Docker 网络隔离
docker network create vnc-network
docker run --network vnc-network ...
```

### 2. 时间限制

```python
# 设置会话超时
import asyncio

async def with_timeout(coro, timeout=300):
    """带超时的操作"""
    try:
        return await asyncio.wait_for(coro, timeout)
    except asyncio.TimeoutError:
        print("Operation timeout!")
        raise
```

### 3. 访问审计

```python
import logging
from datetime import datetime

class AuditLogger:
    """审计日志"""
    
    def __init__(self):
        self.logger = logging.getLogger("audit")
    
    def log_access(self, user: str, action: str, target: str):
        """记录访问"""
        self.logger.info(
            f"[{datetime.now()}] User={user} Action={action} Target={target}"
        )
    
    def log_failure(self, user: str, action: str, reason: str):
        """记录失败"""
        self.logger.warning(
            f"[{datetime.now()}] FAILED User={user} Action={action} Reason={reason}"
        )
```

### 4. 备份与恢复

```bash
# 定期备份配置
cp config.json config.json.backup.$(date +%Y%m%d)

# 备份重要数据
tar -czf backup-$(date +%Y%m%d).tar.gz screenshots/ logs/ config/
```

---

## 紧急情况处理

### VNC 被未授权访问

**立即执行：**
```bash
# 1. 停止 VNC 容器
docker stop vnc-server

# 2. 更改密码
docker run -e VNC_PW=$(openssl rand -base64 32) ...

# 3. 检查访问日志
docker logs vnc-server | grep -i "connected"

# 4. 通知相关人员
```

### 数据泄露

**响应步骤：**
1. 立即停止自动化脚本
2. 更改所有相关密码
3. 检查访问日志
4. 评估泄露范围
5. 通知受影响方
6. 报告安全事件

---

## 更新与支持

### 安全更新

**保持更新：**
```bash
# 更新依赖
pip install --upgrade playwright
playwright install chromium

# 更新 Docker 镜像
docker pull theasp/novnc:latest
```

### 获取帮助

**安全相关：**
- 发现安全漏洞：请通过私信报告，不要公开 Issue
- 安全问题咨询：security@example.com

**技术支持：**
- GitHub Issues（非安全问题）
- 文档：https://github.com/wangzjpku/python-skill-VNC/tree/main/docs
- 社区讨论：GitHub Discussions

---

## 总结

⚠️ **记住：**

1. **安全第一** - 始终保护访问凭据
2. **合法使用** - 只操作有权限的系统
3. **了解限制** - 清楚知道工具的局限性
4. **保持更新** - 及时应用安全补丁
5. **承担责任** - 使用者对操作负责

**使用本工具即表示您已阅读并同意以上条款。**

---

**最后更新：** 2024-02-05

**版本：** v1.0.0
