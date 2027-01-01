from flask import session, request, redirect, flash
from database.mysqlconnection import connect_db

def login(username, password):
    conn = connect_db()
    if conn is None:
        return False
    try:
        cursor = conn.cursor()
        # ❌ Lỗ hổng A03: Injection - SQL Injection
        query = f"SELECT id, is_admin FROM users WHERE username = '{username}' AND password = '{password}'"
        cursor.execute(query)
        user = cursor.fetchone()
    finally:
        conn.close()
    if user:
        session["user"] = username
        session["user_id"] = user[0]
        session["is_admin"] = user[1]
        return True
    return False  # ❌ A09: Security Logging Failures - Không log thất bại

def login_user():
    username = request.form["username"]
    password = request.form["password"]
    if login(username, password):
        is_admin = session.get("is_admin", 0)
        flash("✅ Đăng nhập thành công!")
        if is_admin == 1:
            return redirect("/admin")
        else:
            return redirect("/home")
    flash("❌ Sai tài khoản hoặc mật khẩu!")
    return redirect("/login")