"""
自动配置 TightVNC 允许 loopback 连接
"""

import winreg
import os
import subprocess
import sys

def configure_tightvnc_loopback():
    """配置 TightVNC 允许 loopback 连接"""
    print("="*60)
    print("配置 TightVNC Loopback 连接")
    print("="*60)
    print()

    # TightVNC 安装路径
    tvn_path = r"D:\Program Files\TightVNC"
    tvnserver = os.path.join(tvn_path, "tvnserver.exe")

    if not os.path.exists(tvnserver):
        print(f"[X] 找不到 TightVNC: {tvn_path}")
        return False

    print(f"[*] TightVNC 路径: {tvnserver}")
    print()

    # 方法 1: 尝试通过注册表配置
    print("[方法 1] 尝试修改注册表...")
    try:
        # 尝试多个注册表位置
        registry_paths = [
            (r"SOFTWARE\TightVNC\Server", "AllowLoopback"),
            (r"SOFTWARE\TightVNC\ServerIPAccess", "0.0.0.0/8"),
        ]

        for path, value in registry_paths:
            print(f"    检查: HKLM\\{path}")
            try:
                key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path, 0, winreg.KEY_WRITE)
                winreg.SetValueEx(key, value, 0, winreg.REG_DWORD, 1)
                winreg.CloseKey(key)
                print(f"    [OK] 已设置: {value} = 1")
            except FileNotFoundError:
                print(f"    [!] 注册表项不存在")
            except Exception as e:
                print(f"    [!] 错误: {e}")

    except Exception as e:
        print(f"    [X] 注册表配置失败: {e}")

    print()

    # 方法 2: 使用命令行配置
    print("[方法 2] 尝试命令行配置...")
    try:
        # TightVNC 可能支持的命令行选项
        result = subprocess.run(
            [tvnserver, "-controlapp", "-setloopback", "1"],
            capture_output=True,
            text=True,
            timeout=5
        )
        print(f"    输出: {result.stdout}")
        print(f"    错误: {result.stderr}")
    except Exception as e:
        print(f"    [!] 命令行配置失败: {e}")

    print()

    # 方法 3: 提供手动配置步骤
    print("[方法 3] 手动配置步骤...")
    print()
    print("请按照以下步骤操作:")
    print("  1. 在系统托盘找到 TightVNC 图标（可能需要展开隐藏图标）")
    print("  2. 双击图标打开 TightVNC Server Configuration")
    print("  3. 点击 'Administration' (管理) 页")
    print("  4. 勾选 'Allow loopback connections' (允许回环连接)")
    print("  5. 点击 'Apply' 和 'OK'")
    print()

    # 尝试打开配置界面
    print("[*] 正在打开 TightVNC 配置...")
    try:
        subprocess.Popen([tvnserver])
        print("[OK] TightVNC 配置已打开")
    except Exception as e:
        print(f"[X] 无法打开配置: {e}")

    print()
    print("="*60)
    print("配置完成后，按 Enter 键测试连接...")
    print("="*60)
    input()

    return True

def test_vnc_connection():
    """测试 VNC 连接"""
    import socket

    print()
    print("[*] 测试 VNC 连接...")

    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3)
        result = sock.connect_ex(('localhost', 5900))
        sock.close()

        if result == 0:
            print("[OK] VNC 端口 5900 已开放")
            return True
        else:
            print("[!] VNC 端口 5900 未开放")
            return False
    except Exception as e:
        print(f"[X] 测试失败: {e}")
        return False

if __name__ == '__main__':
    if configure_tightvnc_loopback():
        test_vnc_connection()
