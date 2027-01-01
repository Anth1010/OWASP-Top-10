import mysql.connector
from mysql.connector import Error

class UserModel:
    def __init__(self):
        self.connection = None

    def create_connection(self):
        if self.connection is None:
            try:
                self.connection = mysql.connector.connect(
                    host="localhost",
                    user="root",
                    password="123456",  # ❌ A05: Security Misconfiguration - Hardcode mật khẩu
                    database="mydatabase"
                )
            except Error as e:
                print(f"❌ Lỗi kết nối MySQL: {e}")

    def get_all_users(self):
        try:
            self.create_connection()
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("SELECT * FROM users")
            return cursor.fetchall()
        except Error as e:
            print(f"❌ Lỗi lấy danh sách users: {e}")
            return []

    def add_user(self, username, password):
        try:
            self.create_connection()
            cursor = self.connection.cursor()
            cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, password))
            self.connection.commit()
            return True
        except Error as e:
            print(f"❌ Lỗi thêm user: {e}")
            return False

    def delete_user(self, user_id):
        try:
            self.create_connection()
            cursor = self.connection.cursor()
            cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
            self.connection.commit()
            return True
        except Error as e:
            print(f"❌ Lỗi xoá user: {e}")
            return False
        
    def get_user_by_username(self, username):
        self.create_connection()
        cursor = self.connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        return cursor.fetchone()

    def get_user_by_id(self, user_id):
        # Thêm hàm để hỗ trợ lỗ hổng A02
        self.create_connection()
        cursor = self.connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
        return cursor.fetchone()