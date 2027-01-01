from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify, flash
from model.user_model import UserModel
from database.mysqlconnection import connect_db
from utils.auth import login_required

admin_bp = Blueprint("admin", __name__)
user_model = UserModel()

@admin_bp.route("/admin")
@login_required
def admin_dashboard():
    if session.get("is_admin", 0) != 1:
        flash("❌ Bạn không có quyền truy cập!")
        return redirect("/login")
    users = user_model.get_all_users()
    return render_template("admin.html", users=users)

@admin_bp.route("/admin/add", methods=["POST"])
@login_required
def add_user():
    if session.get("is_admin", 0) != 1:
        flash("❌ Bạn không có quyền truy cập!")
        return redirect("/login")
    username = request.form["username"]
    password = request.form["password"]
    user_model.add_user(username, password)
    flash("✅ Đã thêm user!")
    return redirect(url_for("admin.admin_dashboard"))

@admin_bp.route("/admin/delete/<int:user_id>", methods=["POST"])
@login_required
def delete_user(user_id):
    if session.get("is_admin", 0) != 1:
        flash("❌ Bạn không có quyền truy cập!")
        return redirect("/login")
    user_model.delete_user(user_id)
    flash("✅ Đã xóa user!")
    return redirect(url_for("admin.admin_dashboard"))

@admin_bp.route("/admin/user/<int:user_id>")
@login_required
def get_user(user_id):
    if session.get("is_admin", 0) != 1:
        flash("❌ Bạn không có quyền truy cập!")
        return redirect("/login")
    conn = connect_db()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT username FROM users WHERE id = %s", (user_id,))
        user = cursor.fetchone()
        if user:
            return jsonify({"username": user[0]})
        flash("❌ Không tìm thấy user!")
        return redirect("/admin")
    except Exception as e:
        flash("❌ Lỗi: " + str(e))
        return redirect("/admin")
    finally:
        conn.close()