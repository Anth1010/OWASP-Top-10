import mysql.connector
from mysql.connector import Error
import bcrypt
from os import getenv

class UserModel:
    def __init__(self):
        self.connection = None

    def create_connection(self):
        if self.connection is None or not self.connection.is_connected():
            try:
                self.connection = mysql.connector.connect(
                    host=getenv("DB_HOST", "localhost"),
                    user=getenv("DB_USER", "root"),
                    password=getenv("DB_PASSWORD", "your_secure_password"),
                    database=getenv("DB_NAME", "mydatabase"),
                    port=int(getenv("DB_PORT", 3306))
                )
            except Error as e:
                print(f"❌ Lỗi kết nối MySQL: {e}")

    def get_all_users(self):
        try:
            self.create_connection()
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("SELECT id, username, is_admin FROM users")
            return cursor.fetchall()
        except Error as e:
            print(f"❌ Lỗi lấy danh sách users: {e}")
            return []

    def add_user(self, username, password):
        try:
            self.create_connection()
            hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
            cursor = self.connection.cursor()
            cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, hashed_password))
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
        try:
            self.create_connection()
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("SELECT id, username, is_admin FROM users WHERE username = %s", (username,))
            return cursor.fetchone()
        except Error as e:
            print(f"❌ Lỗi lấy user: {e}")
            return None

    def get_user_by_id(self, user_id):
        try:
            self.create_connection()
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("SELECT id, username, is_admin FROM users WHERE id = %s", (user_id,))
            return cursor.fetchone()
        except Error as e:
            print(f"❌ Lỗi lấy user: {e}")
            return None