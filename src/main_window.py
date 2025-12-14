import math
from PySide6.QtWidgets import QVBoxLayout, QMessageBox, QLabel
from PySide6.QtUiTools import QUiLoader
from map_renderer import MapRenderer
from map_data import MapData, MapEdge, add_edge, delete_edge
import path_find
from utils import get_resource_path


class MainWindow:
    def __init__(self):
        # 导入ui文件
        self.ui = QUiLoader().load(get_resource_path("resource/ui/main_window.ui"))
        # 获取节点数据
        self.map_data = MapData()
        # 创建渲染工具
        self.map_renderer = MapRenderer(parent=self.ui.map_widget)
        # 设置地图窗口
        layout = QVBoxLayout(self.ui.map_widget)
        layout.addWidget(self.map_renderer)
        layout.setContentsMargins(0, 0, 0, 0)
        # 关联信号与槽
        self.ui.btn_zoom_in.clicked.connect(self.map_renderer.zoom_in)
        self.ui.btn_zoom_out.clicked.connect(self.map_renderer.zoom_out)
        self.ui.btn_zoom_in.clicked.connect(self.set_statusbar)
        self.ui.btn_zoom_out.clicked.connect(self.set_statusbar)
        self.ui.btn_show_name.clicked.connect(self.map_renderer.show_name)
        self.ui.btn_show_distance.clicked.connect(self.map_renderer.show_distance)
        self.ui.btn_show_path.clicked.connect(self.map_renderer.show_path)
        self.ui.btn_show_name.clicked.connect(self.show_status_widget)
        self.ui.btn_show_distance.clicked.connect(self.show_status_widget)
        self.ui.btn_show_path.clicked.connect(self.show_status_widget)
        self.ui.btn_show_name.clicked.connect(self.set_btn)
        self.ui.btn_show_distance.clicked.connect(self.set_btn)
        self.ui.btn_show_path.clicked.connect(self.set_btn)
        self.ui.btn_find_path.clicked.connect(self.finding_path)
        self.ui.btn_reset.clicked.connect(self.reset)
        self.ui.btn_add_edge.clicked.connect(self.edge_operation)
        self.map_renderer.scale_changed_signal.signal.connect(self.set_statusbar)
        self.map_renderer.node_changed_signal.signal.connect(self.reset)
        self.map_renderer.set_start_signal.connect(self.set_start)
        self.map_renderer.set_end_signal.connect(self.set_end)
        self.map_renderer.selected_vertex_change_signal.connect(self.show_selected_vertex)
        # 初始化副屏
        self.show_status_widget()
        self.show_selected_vertex()
        # 初始化按钮
        self.set_btn()
        # 初始化下拉框
        self.set_combobox()
        # 设置路径标签换行策略
        self.ui.label_path.setWordWrap(True)
        # 初始化statusBar
        self.label = QLabel()
        self.ui.statusBar().addPermanentWidget(self.label)
        self.set_statusbar()

    # 设置副屏显示内容
    def show_status_widget(self):
        self.ui.label_show_name.setText("地名：显示" if self.map_renderer.is_showing_name else "地名：隐藏")
        self.ui.label_show_distance.setText("距离：显示" if self.map_renderer.is_showing_distance else "距离：隐藏")
        self.ui.label_show_path.setText("路径：显示" if self.map_renderer.is_showing_path else "路径：隐藏")

    # 设置选中顶点文本
    def show_selected_vertex(self):
        str1 = self.map_renderer.edge_vertex_list[0].name if self.map_renderer.edge_vertex_list[
                                                                 0] != "未选择" else "未选择"
        str2 = self.map_renderer.edge_vertex_list[1].name if self.map_renderer.edge_vertex_list[
                                                                 1] != "未选择" else "未选择"
        self.ui.label_edge_selected.setText(f"选中的顶点：{str1}   and   {str2}")

    # 设置按钮
    def set_btn(self):
        self.ui.btn_show_name.setText("隐藏地名" if self.map_renderer.is_showing_name else "显示地名")
        self.ui.btn_show_distance.setText("隐藏距离" if self.map_renderer.is_showing_distance else "显示距离")
        self.ui.btn_show_path.setText("隐藏路径" if self.map_renderer.is_showing_path else "显示路径")
        # 隐藏路径时禁用另外两个按钮
        self.ui.btn_show_name.setEnabled(self.map_renderer.is_showing_path)
        self.ui.btn_show_distance.setEnabled(self.map_renderer.is_showing_path)

    # 设置下拉框
    def set_combobox(self):
        self.ui.cbbox_select_start.clear()
        self.ui.cbbox_select_end.clear()
        for node in self.map_data.nodes:
            if node.name == str(node.node_id):
                continue
            self.ui.cbbox_select_start.addItem(node.name, node.node_id)
            self.ui.cbbox_select_end.addItem(node.name, node.node_id)

    # 设置起点
    def set_start(self, node_id):
        target_index = self.ui.cbbox_select_start.findData(node_id)
        if target_index != -1:
            self.ui.cbbox_select_start.setCurrentIndex(target_index)
        else:
            self.ui.cbbox_select_start.setCurrentIndex(0)
            QMessageBox.critical(self.ui.map_widget, "错误", "设置起点失败！\n请选择带地名的节点！")

    # 设置终点
    def set_end(self, node_id):
        target_index = self.ui.cbbox_select_end.findData(node_id)
        if target_index != -1:
            self.ui.cbbox_select_end.setCurrentIndex(target_index)
        else:
            self.ui.cbbox_select_end.setCurrentIndex(0)
            QMessageBox.critical(self.ui.map_widget, "错误", "设置终点失败！\n请选择带地名的节点！")

    # 执行边操作
    def edge_operation(self):
        for item in self.map_renderer.edge_vertex_list:
            if item == "未选择":
                QMessageBox.critical(self.ui.map_widget, "错误", "请选择正确的顶点！")
                return
        node_1, node_2 = self.map_renderer.edge_vertex_list
        is_existed = False
        for item in self.map_data.edges:
            if item.node1.node_id == node_1.node_id and item.node2.node_id == node_2.node_id or item.node1.node_id == node_2.node_id and item.node2.node_id == node_1.node_id:
                is_existed = True
        if is_existed:
            ok = QMessageBox.question(
                self.ui.map_widget,
                "确认删除",
                "该路径已存在！是否要删除该路径？",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            # 判断用户选择
            if ok == QMessageBox.Yes:
                success = delete_edge(node_1.node_id, node_2.node_id)
                if success:
                    QMessageBox.information(self.ui.map_widget, "成功", "路径删除成功！")
                    self.reset()
                else:
                    QMessageBox.critical(self.ui.map_widget, "错误", "路径删除失败！")
            else:
                QMessageBox.information(self.ui.map_widget, "提示", "已取消删除操作!")
        else:
            distance = round(math.hypot(node_1.x - node_2.x, node_1.y - node_2.y))
            success = add_edge(node_1.node_id, node_2.node_id, distance)
            if success:
                QMessageBox.information(self.ui.map_widget, "成功", "路径新增成功！")
                self.reset()
            else:
                QMessageBox.critical(self.ui.map_widget, "错误", "路径新增失败！")

    # 显示最短路径走法
    def finding_path(self):
        start = self.ui.cbbox_select_start.itemData(self.ui.cbbox_select_start.currentIndex())
        end = self.ui.cbbox_select_end.itemData(self.ui.cbbox_select_end.currentIndex())
        if start == 0 or end == 0 or start == end:
            QMessageBox.critical(self.ui.centralwidget, "错误", "路径寻找失败，请选择正确的地点！")
            self.reset()
            return
        distance, path = path_find.dijkstra(self.map_data.adj_list, start, end)
        if distance is None and path is None:
            QMessageBox.critical(self.ui.centralwidget, "错误", "地点不可达，请确认地图是否连通！")
            return
        nodes = []
        edges = []
        path_str = f"最短路径：共计{distance * 0.8:.1f}m\n"
        for index in path:
            nodes.append(self.map_data.nodes[index])
            if index == end:
                path_str += self.map_data.nodes[index].name + "（终点）"
                continue
            if self.map_data.nodes[index].name != str(self.map_data.nodes[index].node_id):
                path_str += self.map_data.nodes[index].name + "  ——>\n"
        for pair in zip(path, path[1:]):
            edges.append(MapEdge(self.map_data.nodes[pair[0]], self.map_data.nodes[pair[1]],
                                 self.map_data.edge_to_distance[pair]))
        self.map_renderer.selected_nodes = nodes
        self.map_renderer.selected_edges = edges
        self.ui.label_path.setText(path_str)
        self.map_renderer.update()

    # 重置
    def reset(self):
        self.map_data = MapData()
        self.map_renderer.map_data = MapData()
        self.set_combobox()
        self.ui.cbbox_select_start.setCurrentIndex(0)
        self.ui.cbbox_select_end.setCurrentIndex(0)
        self.map_renderer.selected_nodes = []
        self.map_renderer.selected_edges = []
        self.map_renderer.is_showing_path = True
        self.map_renderer.is_showing_name = True
        self.map_renderer.is_showing_distance = True
        self.map_renderer.edge_vertex_list = ["未选择", "未选择"]
        self.show_selected_vertex()
        self.set_btn()
        self.show_status_widget()
        self.ui.label_path.setText("最短路径：未查找")
        self.map_renderer.update()

    # 显示比例尺
    def set_statusbar(self):
        self.label.setText(f"当前比例尺：1px : {0.8 / self.map_renderer.zoom_scale:.2f}m")
