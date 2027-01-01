from flask import session, request, redirect, flash
from database.mysqlconnection import connect_db
import bcrypt
import logging

# Cấu hình logging
logging.basicConfig(
    filename='app.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def login(username, password):
    conn = connect_db()
    if conn is None:
        logging.error("Không thể kết nối đến database")
        return False
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id, password, is_admin FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()
        if user and bcrypt.checkpw(password.encode('utf-8'), user[1].encode('utf-8')):
            session["user"] = username
            session["user_id"] = user[0]
            session["is_admin"] = user[2]
            logging.info(f"Đăng nhập thành công: {username}")
            return True
        logging.warning(f"Đăng nhập thất bại: {username}")
        return False
    except Exception as e:
        logging.error(f"Lỗi đăng nhập: {username} - {str(e)}")
        return False
    finally:
        conn.close()

def login_user():
    username = request.form["username"]
    password = request.form["password"]
    if login(username, password):
        is_admin = session.get("is_admin", 0)
        flash("✅ Đăng nhập thành công!")
        if is_admin == 1:
            return redirect("/admin")
        return redirect("/home")
    flash("❌ Sai tài khoản hoặc mật khẩu!")
    return redirect("/login")