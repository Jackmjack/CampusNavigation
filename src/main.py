from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication
from main_window import MainWindow
from utils import get_resource_path

app = QApplication()
# 设置窗口图标
app.setWindowIcon(QIcon(get_resource_path("resource/icon/icon.ico")))
window = MainWindow()
window.ui.show()

app.exec()
