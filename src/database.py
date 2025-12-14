import sqlite3
from utils import get_resource_path


class Database:
    def __init__(self):
        # 创建数据库连接
        self.con = None
        try:
            # 数据库文件路径
            self.con = sqlite3.connect(get_resource_path("resource/database/campus_map.db"))
            # 创建游标
            self.cursor = self.con.cursor()
            # 查询点数据
            self.cursor.execute("SELECT * FROM node_table")
            self.node_data = self.cursor.fetchall()
            # 查询边数据
            self.cursor.execute("SELECT node_1,node_2,distance FROM edge_table")
            self.edge_data = self.cursor.fetchall()
        # 异常处理
        except Exception as e:
            print('Error: ', e)
        finally:
            # 关闭数据库连接
            if self.con:
                self.con.close()

    def execute(self, sql):
        # 创建数据库连接
        self.con = None
        try:
            # 数据库文件路径
            self.con = sqlite3.connect(get_resource_path("resource/database/campus_map.db"))
            # 创建游标
            self.cursor = self.con.cursor()
            # 执行sql语句
            self.cursor.execute(sql)
            self.con.commit()
            return True
        # 异常处理
        except Exception as e:
            print('Error: ', e)
            return False
        finally:
            # 关闭数据库连接
            if self.con:
                self.con.close()
