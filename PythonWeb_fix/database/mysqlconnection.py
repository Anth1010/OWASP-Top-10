import mysql.connector
from os import getenv

def connect_db():
    try:
        conn = mysql.connector.connect(
            host=getenv("DB_HOST", "localhost"),
            user=getenv("DB_USER", "root"),
            password=getenv("DB_PASSWORD", "your_secure_password"),
            database=getenv("DB_NAME", "mydatabase"),
            port=int(getenv("DB_PORT", 3306))
        )
        cursor = conn.cursor()
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) NOT NULL UNIQUE,
            password VARCHAR(255) NOT NULL,
            is_admin TINYINT(1) NOT NULL DEFAULT 0
        )
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            description TEXT,
            deadline DATE,
            status BOOLEAN NOT NULL DEFAULT 0,
            user_id INT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """)
        cursor.execute("SELECT COUNT(*) FROM users WHERE username = 'admin'")
        if cursor.fetchone()[0] == 0:
            import bcrypt
            hashed_password = bcrypt.hashpw("admin".encode('utf-8'), bcrypt.gensalt())
            cursor.execute("INSERT INTO users (username, password, is_admin) VALUES (%s, %s, %s)", 
                         ('admin', hashed_password, 1))
            print("✅ Đã tạo user admin mặc định.")
        conn.commit()
        print("✅ Đã kết nối đến MySQL và tạo bảng nếu chưa có.")
        return conn
    except mysql.connector.Error as err:
        print(f"❌ Lỗi kết nối: {err}")
        return None