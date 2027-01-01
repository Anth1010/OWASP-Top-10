import mysql.connector

def connect_db():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="123456",  # ❌ A05: Security Misconfiguration - Hardcode mật khẩu
            database="mydatabase",
            port=3306
        )
        cursor = conn.cursor()
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) NOT NULL UNIQUE,
            password VARCHAR(255) NOT NULL
        )
        """)
        cursor.execute("""
            SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_NAME = 'users' AND COLUMN_NAME = 'is_admin'
        """)
        if cursor.fetchone()[0] == 0:
            cursor.execute("ALTER TABLE users ADD COLUMN is_admin TINYINT(1) NOT NULL DEFAULT 0")
            print("✅ Cột is_admin đã được thêm vào bảng users.")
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
            cursor.execute("INSERT INTO users (username, password, is_admin) VALUES ('admin', 'admin', 1)")
            print("✅ Đã tạo user admin mặc định.")
        conn.commit()
        print("✅ Đã kết nối đến MySQL LOCAL và tạo bảng nếu chưa có.")
        return conn
    except mysql.connector.Error as err:
        print(f"❌ Lỗi kết nối: {err}")
        return None