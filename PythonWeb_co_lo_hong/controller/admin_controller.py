from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify, flash
from model.user_model import UserModel
from database.mysqlconnection import connect_db

admin_bp = Blueprint("admin", __name__)
user_model = UserModel()

@admin_bp.route("/admin")
def admin_dashboard():
    # ❌ KHÔNG kiểm tra quyền is_admin
    #if "user" not in session:
    #return redirect("/login")

    users = user_model.get_all_users()
    return render_template("admin.html", users=users)

@admin_bp.route("/admin/add", methods=["POST"])
def add_user():
    # ❌ KHÔNG kiểm tra quyền admin
    if "user" not in session:
        return redirect("/login")

    username = request.form["username"]
    password = request.form["password"]
    user_model.add_user(username, password)
    return redirect(url_for("admin.admin_dashboard"))

@admin_bp.route("/admin/delete/<int:user_id>", methods=["POST"])
def delete_user(user_id):
    # ❌ KHÔNG kiểm tra quyền admin
    if "user" not in session:
        return redirect("/login")

    user_model.delete_user(user_id)
    return redirect(url_for("admin.admin_dashboard"))

@admin_bp.route("/admin/user/<int:user_id>")
def get_user(user_id):
    # ❌ Thêm lỗ hổng A01: Broken Access Control - Bỏ kiểm tra quyền
    conn = connect_db()
    cursor = conn.cursor()
    try:
        cursor.execute(f"SELECT username, password FROM users WHERE id = {user_id}")
        user = cursor.fetchone()
        if user:
            return jsonify({"username": user[0], "password": user[1]})
        else:
            flash("❌ Không tìm thấy user!")
            return redirect("/admin")
    except Exception as e:
        flash("❌ Lỗi: " + str(e))
        return redirect("/admin")
    finally:
        conn.close()