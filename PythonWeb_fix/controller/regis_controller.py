from flask import request, redirect, flash
from model.task_model import TaskModel
from database.mysqlconnection import connect_db
import bcrypt

def register(username, password, confirm_password):
    if password != confirm_password:
        flash("❌ Mật khẩu xác nhận không khớp!")
        return False
    task_model = TaskModel()
    conn = connect_db()
    if conn is None:
        flash("❌ Không thể kết nối đến database!")
        return False
    cursor = conn.cursor()
    try:
        # ❌ Thêm lỗ hổng A03: Injection - SQL Injection
        # query = f"SELECT * FROM users WHERE username = '{username}'"
        # cursor.execute(query)
        # existing_user = cursor.fetchone()

        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        existing_user = cursor.fetchone()
        
        if existing_user:
            flash("❌ Tên đăng nhập đã tồn tại!")
            return False
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, hashed_password))
        conn.commit()
        print("✅ Đăng ký thành công!")
        return True
    except Exception as e:
        print(f"❌ Lỗi đăng ký: {e}")
        flash("❌ Lỗi đăng ký: " + str(e))
        return False
    finally:
        conn.close()

def register_user():
    username = request.form["username"]
    password = request.form["password"]
    confirm_password = request.form["confirm_password"]
    if register(username, password, confirm_password):
        flash("✅ Đăng ký thành công!")
        return redirect("/")
    return redirect("/regis")