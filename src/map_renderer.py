import math
from PySide6.QtWidgets import QWidget, QMenu, QInputDialog, QLineEdit, QMessageBox, QWidgetAction, QLabel
from PySide6.QtGui import QPixmap, QPainter, QBrush, QColor, QFont, QPen, QAction
from PySide6.QtCore import Qt, QPointF, QRectF, QObject, Signal
from map_data import MapData, add_node, delete_node, alter_name
from utils import get_resource_path


class SignalSender(QObject):
    signal = Signal()


class MapRenderer(QWidget):
    # 定义带参信号
    set_start_signal = Signal(int)
    set_end_signal = Signal(int)
    selected_vertex_change_signal = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        # 导入地图图片
        self.map_image = QPixmap(get_resource_path("resource/image/campus_map.png"))
        # 地图绘制起点坐标
        self.x = 0
        self.y = 0
        # 处理缩放事件
        self.zoom_scale = 0.5
        self.min_zoom = 0.5
        self.max_zoom = 2.0
        self.zoom_step = 0.05
        # 处理拖拽事件
        self.is_dragging = False
        self.last_mouse_pos = QPointF(0, 0)
        self.offset = QPointF(0, 0)
        # 右键选中位置
        self.selected_pos = QPointF(-1000, -1000)
        # 右键选中节点
        self.mouse_selected_node = None
        # 节点选择范围
        self.click_radius = 15
        # 边操作相关节点
        self.edge_vertex_list = ["未选择", "未选择"]
        # 获取地图数据
        self.map_data = MapData()
        self.selected_nodes = []
        self.selected_edges = []
        # 设置渲染配置
        self.node_color = QColor(255, 50, 50)
        self.node_name_color = QColor(50, 50, 255)
        self.font = QFont()
        self.font.setBold(True)
        self.edge_color = QColor(225, 157, 69)
        self.path_color = QColor(0, 0, 255)
        self.edge_width = 3
        self.edge_text_color = QColor(0, 0, 0)
        self.is_showing_name = True
        self.is_showing_distance = True
        self.is_showing_path = True
        # 定义比例尺改变信号
        self.scale_changed_signal = SignalSender()
        # 定义节点新增成功信号
        self.node_changed_signal = SignalSender()

    # 控制地名显示
    def show_name(self):
        self.is_showing_name = False if self.is_showing_name else True
        self.update()

    # 控制距离显示
    def show_distance(self):
        self.is_showing_distance = False if self.is_showing_distance else True
        self.update()

    # 控制路径显示
    def show_path(self):
        self.is_showing_path = False if self.is_showing_path else True
        self.is_showing_name = True if self.is_showing_path else False
        self.is_showing_distance = True if self.is_showing_path else False
        self.update()

    # 放大地图
    def zoom_in(self):
        if self.zoom_scale < self.max_zoom:
            self.zoom_scale += self.zoom_step
            self.scale_changed_signal.signal.emit()
            self.update()

    # 缩小地图
    def zoom_out(self):
        if self.zoom_scale > self.min_zoom:
            self.zoom_scale -= self.zoom_step
            self.scale_changed_signal.signal.emit()
            self.update()

    # 处理鼠标滚轮事件
    def wheelEvent(self, event):
        wheel_delta = event.angleDelta().y()
        if wheel_delta > 0:
            self.zoom_in()
        else:
            self.zoom_out()

    # 处理鼠标点击事件
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.is_dragging = True
            self.last_mouse_pos = event.position()
        elif event.button() == Qt.RightButton:
            self.mouse_selected_node = self.find_node_by_click(event.position())
            '''if self.mouse_selected_node:
                print(f"id:{self.mouse_selected_node.node_id},name:{self.mouse_selected_node.name}")
            else:
                print("select no node")'''

    # 重写右键菜单事件
    def contextMenuEvent(self, event, /):
        # 初始化选中位置
        self.selected_pos = QPointF(0, 0)
        # 获取点击处地图坐标
        map_x, map_y = self.screen_to_map_pos(event.pos())
        self.selected_pos = QPointF(map_x, map_y)
        # 创建菜单
        context_menu = QMenu(self)
        # 设置菜单样式表
        context_menu.setStyleSheet("""
        QMenu {
            background-color: #ffffff;
            font-family: "Microsoft YaHei";
            font-size: 12px;
            color: #333333;
            border: 2px solid #e3e3e3;
        }
        QMenu::item:selected {
            background-color: #e8f0fe;
            color: #1976d2;
        }""")
        # 添加行为
        if self.mouse_selected_node:
            # 已选择节点时菜单
            # 添加提示文本
            tip_action = QWidgetAction(context_menu)
            tip_label = QLabel(self.mouse_selected_node.name, context_menu)
            tip_label.setStyleSheet("""
            QLabel {
                color: #0000ff;
                font-size: 14px;
                padding: 2px 2px;
            }""")
            tip_action.setDefaultWidget(tip_label)
            context_menu.addAction(tip_action)
            # 添加菜单功能
            alter_node_action = QAction("修改名称", self)
            delete_node_action = QAction("删除地点", self)
            set_start_action = QAction("设为起点", self)
            set_end_action = QAction("设为终点", self)
            edge_operation_action = QAction("设为顶点", self)
            context_menu.addAction(alter_node_action)
            context_menu.addAction(delete_node_action)
            context_menu.addAction(set_start_action)
            context_menu.addAction(set_end_action)
            context_menu.addAction(edge_operation_action)
            # 绑定槽函数
            alter_node_action.triggered.connect(self.alter_node_action_triggerd)
            delete_node_action.triggered.connect(self.delete_node_action_triggered)
            set_start_action.triggered.connect(self.set_start_action_triggered)
            set_end_action.triggered.connect(self.set_end_action_triggered)
            edge_operation_action.triggered.connect(self.edge_operation_action_triggered)
        else:
            # 未选择节点时菜单
            add_node_action = QAction("新增地点", self)
            context_menu.addAction(add_node_action)
            # 绑定槽函数
            add_node_action.triggered.connect(self.add_node_action_triggered)
        # 显示菜单
        context_menu.exec(event.globalPos())

    # 处理鼠标移动事件
    def mouseMoveEvent(self, event):
        if self.is_dragging:
            diff = event.position() - self.last_mouse_pos
            self.offset += diff
            self.last_mouse_pos = event.position()
            self.update()

    # 处理鼠标松开事件
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.is_dragging = False

    # 将屏幕坐标转换为地图坐标
    def screen_to_map_pos(self, screen_pos):
        map_x = round((screen_pos.x() - self.x) / self.zoom_scale)
        map_y = round((screen_pos.y() - self.y) / self.zoom_scale)
        return map_x, map_y

    # 判断点击的是哪个点
    def find_node_by_click(self, pos):
        # 获取点击位置
        click_x, click_y = self.screen_to_map_pos(pos)
        # 初始化最小距离
        min_distance = float('inf')
        target_node = None
        # 遍历所有节点
        for node in self.map_data.nodes:
            # 计算距离
            distance = math.hypot(node.x - click_x, node.y - click_y)
            # 找到距离在范围内且最短的节点
            if distance <= self.click_radius and distance < min_distance:
                min_distance = distance
                target_node = node
        return target_node

    # 选择新增节点
    def add_node_action_triggered(self):
        # 显示新增节点输入框
        node_name, ok = QInputDialog.getText(
            self,
            "新增地点",
            f"请输入地点名称（ id：{len(self.map_data.nodes)}, 坐标：({int(self.selected_pos.x())},{int(self.selected_pos.y())}) ）："
        )
        if not ok:
            return
        if not node_name.strip():
            QMessageBox.critical(self, "错误", "请输入正确的名称！")
            return
        if self.check_name(node_name.strip()):
            QMessageBox.critical(self, "错误", "该地点已存在！")
            return
        success = add_node(node_name.strip(), self.selected_pos)
        if success:
            QMessageBox.information(self, "成功", "节点新增成功！")
            self.map_data = MapData()
            self.selected_nodes = self.map_data.nodes
            self.selected_edges = self.map_data.edges
            self.node_changed_signal.signal.emit()
            self.update()
        else:
            QMessageBox.critical(self, "错误", "节点新增失败！")

    # 选择修改名称
    def alter_node_action_triggerd(self):
        node_name, ok = QInputDialog.getText(
            self,
            "修改名称",
            f"请输入新地点名称（ 原名：{self.mouse_selected_node.name} ）："
        )
        if not ok:
            return
        if not node_name.strip():
            QMessageBox.critical(self, "错误", "请输入正确的名称！")
            return
        if self.check_name(node_name.strip()):
            QMessageBox.critical(self, "错误", "该地点已存在！")
            return
        success = alter_name(self.mouse_selected_node, node_name)
        if success:
            QMessageBox.information(self, "成功", "名称修改成功！")
            self.map_data = MapData()
            self.selected_nodes = self.map_data.nodes
            self.selected_edges = self.map_data.edges
            self.node_changed_signal.signal.emit()
            self.update()
        else:
            QMessageBox.critical(self, "错误", "名称修改失败！")

    # 删除选择节点
    def delete_node_action_triggered(self):
        ok = QMessageBox.question(
            self,
            "确认删除",
            f"是否确定删除节点「{self.mouse_selected_node.name}」？\n删除后关联的边也会被移除！",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        # 判断用户选择
        if ok == QMessageBox.Yes:
            success = delete_node(self.mouse_selected_node)
            if success:
                QMessageBox.information(self, "成功", "节点删除成功！")
                self.mouse_selected_node = None
                self.map_data = MapData()
                self.selected_nodes = self.map_data.nodes
                self.selected_edges = self.map_data.edges
                self.node_changed_signal.signal.emit()
                self.update()
            else:
                QMessageBox.warning(self, "失败", "节点删除失败！")
        else:
            QMessageBox.information(self, "提示", "已取消删除操作!")

    # 选择设为起点
    def set_start_action_triggered(self):
        self.set_start_signal.emit(self.mouse_selected_node.node_id)

    # 选择设为终点
    def set_end_action_triggered(self):
        self.set_end_signal.emit(self.mouse_selected_node.node_id)

    # 选择设为顶点
    def edge_operation_action_triggered(self):
        if self.edge_vertex_list[0] == "未选择":
            self.edge_vertex_list[0] = self.mouse_selected_node
        else:
            self.edge_vertex_list[1] = self.mouse_selected_node
        self.selected_vertex_change_signal.emit()

    # 查找节点名称
    def check_name(self, name):
        for node in self.map_data.nodes:
            if node.name == name:
                return True
        return False

    # 渲染
    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        # 获取地图原始尺寸
        width = self.map_image.width()
        height = self.map_image.height()
        # 计算缩放限度
        while True:
            scaled_width = width * self.zoom_scale
            scaled_height = height * self.zoom_scale
            if scaled_width < self.width() or scaled_height < self.height():
                self.zoom_scale += 0.05
                self.scale_changed_signal.signal.emit()
            else:
                break
        # 计算地图绘制起点坐标
        self.x = (self.width() - scaled_width) / 2 + self.offset.x()
        self.y = (self.height() - scaled_height) / 2 + self.offset.y()
        # 限制绘制位置
        if self.x > 0:
            self.x = 0
        if self.x + scaled_width < self.width():
            self.x = self.width() - scaled_width
        if self.y > 0:
            self.y = 0
        if self.y + scaled_height < self.height():
            self.y = self.height() - scaled_height
        # 绘制地图
        painter.drawPixmap(int(self.x), int(self.y), int(scaled_width), int(scaled_height), self.map_image)
        # 判断是否绘制路径
        if not self.is_showing_path:
            return
        # 绘制边
        painter.setPen(QPen(self.edge_color, self.edge_width))
        for edge in self.map_data.edges:
            node1 = edge.node1
            node2 = edge.node2
            node1_paint_x = node1.x * self.zoom_scale + self.x
            node1_paint_y = node1.y * self.zoom_scale + self.y
            node2_paint_x = node2.x * self.zoom_scale + self.x
            node2_paint_y = node2.y * self.zoom_scale + self.y
            pos1 = QPointF(node1_paint_x, node1_paint_y)
            pos2 = QPointF(node2_paint_x, node2_paint_y)
            painter.drawLine(pos1, pos2)
            if self.is_showing_distance and not self.selected_nodes:
                mid_pos = QPointF((pos1.x() + pos2.x()) / 2, (pos1.y() + pos2.y()) / 2)
                painter.setPen(self.edge_text_color)
                painter.drawText(mid_pos, f"{edge.distance * 0.8:.1f}m")
                painter.setPen(QPen(self.edge_color, self.edge_width))

        # 绘制最短路径
        painter.setPen(QPen(self.path_color, self.edge_width))
        for edge in self.selected_edges:
            node1 = edge.node1
            node2 = edge.node2
            node1_paint_x = node1.x * self.zoom_scale + self.x
            node1_paint_y = node1.y * self.zoom_scale + self.y
            node2_paint_x = node2.x * self.zoom_scale + self.x
            node2_paint_y = node2.y * self.zoom_scale + self.y
            pos1 = QPointF(node1_paint_x, node1_paint_y)
            pos2 = QPointF(node2_paint_x, node2_paint_y)
            painter.drawLine(pos1, pos2)
            if self.is_showing_distance:
                mid_pos = QPointF((pos1.x() + pos2.x()) / 2, (pos1.y() + pos2.y()) / 2)
                painter.setPen(self.edge_text_color)
                painter.drawText(mid_pos, f"{edge.distance * 0.8:.1f}m")
                painter.setPen(QPen(self.path_color, self.edge_width))

        # 绘制地图节点
        for node in self.map_data.nodes:
            node_paint_x = node.x * self.zoom_scale + self.x
            node_paint_y = node.y * self.zoom_scale + self.y
            center = QPointF(node_paint_x, node_paint_y)
            painter.setBrush(QBrush(self.node_color))
            painter.drawEllipse(center, 3, 3)
            painter.setPen(self.node_name_color)
            if self.is_showing_name:
                if node.name != str(node.node_id):
                    painter.setFont(self.font)
                    text_rect = QRectF(center.x() + 3, center.y() + 3, 12 * len(node.name), 12)
                    painter.drawText(text_rect, Qt.AlignCenter, node.name)
                    # painter.drawText(text_rect, Qt.AlignCenter, str(node.node_id))
