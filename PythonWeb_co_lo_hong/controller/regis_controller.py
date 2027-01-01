from controller.login_controller import login
from model.task_model import TaskModel
from database.mysqlconnection import connect_db
from flask import request, redirect, flash

def register(username, password):
    task_model = TaskModel()
    conn = connect_db()

    if conn is None:
        flash("❌ Không thể kết nối đến database!")
        return False

    cursor = conn.cursor()
    try:
        # ❌ Thêm lỗ hổng A03: Injection - SQL Injection
        query = f"SELECT * FROM users WHERE username = '{username}'"
        cursor.execute(query)
        existing_user = cursor.fetchone()

        if existing_user:
            flash("❌ Tên đăng nhập đã tồn tại!")
            return False

        # ❌ Thêm lỗ hổng A03: Injection - SQL Injection
        query = f"INSERT INTO users (username, password) VALUES ('{username}', '{password}')"
        cursor.execute(query)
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
    # ❌ Thêm lỗ hổng A08: Software and Data Integrity Failures - Bỏ kiểm tra confirm_password
    if register(username, password):
        flash("✅ Đăng ký thành công!")
        return redirect("/")
    else:
        flash("❌ Đăng ký thất bại!")
        return redirect("/regis")