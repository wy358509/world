"""
创建桌面快捷方式
运行此脚本将在桌面创建"青溪镇仙侠世界模拟器"的快捷方式
"""
import os
import sys

def create_desktop_shortcut():
    """创建桌面快捷方式"""
    try:
        import win32com.client
    except ImportError:
        print("正在安装pywin32...")
        os.system("pip install pywin32")
        import win32com.client

    # 获取桌面路径
    desktop = os.path.join(os.path.join(os.environ['USERPROFILE']), 'Desktop')

    # 获取项目路径
    project_dir = os.path.dirname(os.path.abspath(__file__))
    bat_file = os.path.join(project_dir, "启动模拟器.bat")

    # 创建快捷方式
    shortcut_path = os.path.join(desktop, "青溪镇仙侠世界模拟器.lnk")

    shell = win32com.client.Dispatch("WScript.Shell")
    shortcut = shell.CreateShortCut(shortcut_path)
    shortcut.Targetpath = bat_file
    shortcut.WorkingDirectory = project_dir
    shortcut.Description = "青溪镇仙侠世界模拟器"
    shortcut.save()

    print(f"桌面快捷方式创建成功！")
    print(f"位置：{shortcut_path}")
    print(f"\n双击桌面图标即可启动模拟器")

if __name__ == "__main__":
    create_desktop_shortcut()