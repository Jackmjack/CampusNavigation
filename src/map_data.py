from database import Database


class MapNode:
    def __init__(self, node_id, name, x, y):
        self.node_id = node_id
        self.name = name
        self.x = x
        self.y = y


class MapEdge:
    def __init__(self, node1, node2, distance):
        self.node1 = node1
        self.node2 = node2
        self.distance = distance


class MapData:
    def __init__(self):
        # 链接数据库
        self.db = Database()
        self.nodes = [MapNode(0, '未选择', -1000, -1000)]
        # 查询节点数据
        for row in self.db.node_data:
            node_id, name, x, y = row
            while node_id != len(self.nodes):
                self.nodes.append(MapNode(len(self.nodes), '', -1000, -1000))
            self.nodes.append(MapNode(*row))
        self.edges = []
        # 查询边数据
        for row in self.db.edge_data:
            self.edges.append(MapEdge(self.nodes[row[0]], self.nodes[row[1]], row[2]))
        # 创建边对权值的字典
        self.edge_to_distance = {}
        for node1, node2, dist in self.db.edge_data:
            self.edge_to_distance[(node1, node2)] = dist
            self.edge_to_distance[(node2, node1)] = dist
        # 创建邻接表
        self.adj_list = self.build_adjacency_list()

    # 创建邻接表
    def build_adjacency_list(self):
        adj = {}
        for node1, node2, distance in self.db.edge_data:
            if node1 not in adj:
                adj[node1] = {}
            adj[node1][node2] = distance
            if node2 not in adj:
                adj[node2] = {}
            adj[node2][node1] = distance
        return adj


# 添加节点
def add_node(node_name, pos):
    db = Database()
    sql = f"INSERT INTO node_table (name, x, y) VALUES ('{node_name}', {pos.x()}, {pos.y()})"
    return db.execute(sql)


# 删除节点
def delete_node(node):
    db = Database()
    sql1 = f"DELETE FROM node_table WHERE id = {node.node_id}"
    sql2 = f"DELETE FROM edge_table WHERE node_1 = {node.node_id} OR node_2 = {node.node_id}"
    return db.execute(sql1) and db.execute(sql2)


# 添加边
def add_edge(id_1, id_2, distance):
    db = Database()
    sql = f"INSERT INTO edge_table (node_1, node_2, distance) VALUES ({id_1}, {id_2}, {distance})"
    return db.execute(sql)


# 删除边
def delete_edge(id_1, id_2):
    db = Database()
    sql = f"DELETE FROM edge_table WHERE node_1 = {id_1} AND node_2 = {id_2} OR node_1 = {id_2} AND node_2 = {id_1}"
    return db.execute(sql)


# 修改节点名称
def alter_name(node, name):
    db = Database()
    sql = f"UPDATE node_table SET name = '{name}' WHERE id = {node.node_id}"
    return db.execute(sql)
