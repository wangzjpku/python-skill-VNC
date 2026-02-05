"""
检查并修复 TightVNC Loopback 配置
"""

import winreg
import os
import subprocess

def check_and_fix_loopback():
    print("="*60)
    print("检查 TightVNC Loopback 配置")
    print("="*60)
    print()

    # 检查所有可能的注册表位置
    paths_to_check = [
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\TightVNC\Server"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\TightVNC"),
        (winreg.HKEY_CURRENT_USER, r"SOFTWARE\TightVNC\Server"),
        (winreg.HKEY_CURRENT_USER, r"SOFTWARE\TightVNC"),
    ]

    found_settings = {}

    for root, path in paths_to_check:
        print(f"[*] 检查: {root}\\\\{path}")
        try:
            key = winreg.OpenKey(root, path)

            # 列出所有值
            i = 0
            while True:
                try:
                    name, value, type = winreg.EnumValue(key, i)
                    if 'loopback' in name.lower() or 'allow' in name.lower():
                        found_settings[f"{root}\\\\{path}\\\\{name}"] = value
                        print(f"    找到: {name} = {value}")
                    i += 1
                except OSError:
                    break

            winreg.CloseKey(key)
        except FileNotFoundError:
            print(f"    [!] 不存在")
        except Exception as e:
            print(f"    [X] 错误: {e}")

    print()

    # 设置 AllowLoopback = 1
    if not found_settings.get('HKLM\\SOFTWARE\\TightVNC\\Server\\AllowLoopback'):
        print("[*] 尝试设置 AllowLoopback = 1...")
        try:
            key = winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\TightVNC\Server")
            winreg.SetValueEx(key, "AllowLoopback", 0, winreg.REG_DWORD, 1)
            winreg.CloseKey(key)
            print("[OK] 已设置 HKLM\\SOFTWARE\\TightVNC\\Server\\AllowLoopback = 1")
        except Exception as e:
            print(f"[X] 设置失败: {e}")
            print("[*] 需要管理员权限")
    else:
        print(f"[OK] AllowLoopback 已存在")

    print()

    # 列出当前配置
    print("[*] 当前 TightVNC 配置:")
    try:
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\TightVNC\Server")
        i = 0
        while True:
            try:
                name, value, type = winreg.EnumValue(key, i)
                print(f"    {name} = {value}")
                i += 1
            except OSError:
                break
        winreg.CloseKey(key)
    except Exception as e:
        print(f"    [!] 无法读取: {e}")

    print()
    print("="*60)
    print("需要重启 TightVNC Server 才能生效")
    print("="*60)
    print()

if __name__ == '__main__':
    check_and_fix_loopback()
