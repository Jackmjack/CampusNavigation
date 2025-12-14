# src/utils.py
import os
import sys


def get_resource_path(relative_path):
    """
    获取资源的绝对路径（适配开发/打包两种环境）
    :param relative_path: 资源相对于「项目根目录」的路径（如 "resources/images/campus_map.jpg"）
    :return: 资源的绝对路径
    """
    try:
        # 打包后：PyInstaller 创建的临时目录（sys._MEIPASS）
        base_path = sys._MEIPASS
    except Exception:
        # 开发环境：src目录的上级目录 = 项目根目录
        base_path = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

    # 拼接最终路径
    full_path = os.path.join(base_path, relative_path)
    # 确保路径分隔符适配系统（Windows\ / Linux/Mac）
    return os.path.normpath(full_path)
