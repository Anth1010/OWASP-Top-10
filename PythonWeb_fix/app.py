from flask import Flask, render_template, request, Response, redirect, session, flash
import requests
import bcrypt
import os
from dotenv import load_dotenv
from werkzeug.utils import secure_filename
from flask_session import Session
from controller.regis_controller import register_user
from controller.login_controller import login_user
from database.mysqlconnection import connect_db
from controller.home_controller import homepage
from controller.logout_controller import logout_user
from model.task_model import TaskModel
from utils.auth import login_required
from controller.task_controller import (
    task_page,
    add_task,
    delete_task,
    update_task,
    toggle_status,
)
from controller.admin_controller import admin_bp
from urllib.parse import urlparse

# Load biến môi trường
load_dotenv()

app = Flask(
    __name__, static_folder="view/static", template_folder="view/templates"
)
app.secret_key = os.getenv("SECRET_KEY", os.urandom(32))  # Secret key mạnh

# Cấu hình session an toàn
app.config["SESSION_TYPE"] = "filesystem"
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_COOKIE_SECURE"] = True  # Chỉ dùng trên HTTPS
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
Session(app)

# Cấu hình upload file
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "pdf"}
UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Khởi tạo TaskModel và tạo database/bảng
task_model = TaskModel()
task_model.create_database()
task_model.create_table()

# Route chính
@app.route("/")
def index():
    return render_template("index.html")

# Đăng ký
@app.route("/regis", methods=["GET", "POST"])
def regis():
    if request.method == "POST":
        return register_user()
    return render_template("regis.html")

# Đăng nhập
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        return login_user()
    return render_template("login.html")

# Đăng xuất
@app.route("/logout")
def logout():
    return logout_user()

# Trang chủ
@app.route("/home")
@login_required
def home():
    return homepage()

# Trang task
@app.route("/home/task")
@login_required
def task():
    return task_page()

# Thêm task
@app.route("/home/task/add", methods=["POST"])
@login_required
def task_add():
    return add_task()

# Cập nhật task
@app.route("/home/task/update", methods=["POST"])
@login_required
def task_update():
    return update_task()

# Xóa task
@app.route("/home/task/delete/<int:task_id>", methods=["POST"])
@login_required
def task_delete(task_id):
    user_id = session["user_id"]
    task = task_model.get_task_by_id(task_id)
    if task and task["user_id"] == user_id:
        return delete_task(task_id)
    flash("❌ Bạn không có quyền xóa task này!")
    return redirect("/home/task")

# Chuyển đổi trạng thái task
@app.route("/home/task/toggle", methods=["POST"])
@login_required
def task_toggle():
    return toggle_status()

# Đổi mật khẩu
@app.route("/change_password", methods=["POST"])
@login_required
def change_password():
    username = session["user"]
    current_password = request.form["current_password"]
    new_password = request.form["password"]
    confirm_password = request.form["confirm_password"]
    
    # Kiểm tra mật khẩu hiện tại
    conn = connect_db()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT password FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()
        if not user or not bcrypt.checkpw(current_password.encode('utf-8'), user[0].encode('utf-8')):
            flash("❌ Mật khẩu hiện tại không đúng!")
            return redirect("/home")
        
        # Kiểm tra xác nhận mật khẩu mới
        if new_password != confirm_password:
            flash("❌ Mật khẩu xác nhận không khớp!")
            return redirect("/home")
        
        # Cập nhật mật khẩu mới
        hashed_password = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())
        cursor.execute("UPDATE users SET password = %s WHERE username = %s", (hashed_password, username))
        conn.commit()
        flash("✅ Đã đổi mật khẩu thành công!")
    except Exception as e:
        flash("❌ Lỗi đổi mật khẩu: " + str(e))
    finally:
        conn.close()
    return redirect("/home")

# Upload file
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/upload", methods=["POST"])
@login_required
def upload_file():
    if 'file' not in request.files:
        flash("❌ Không có file!")
        return redirect("/home")
    file = request.files["file"]
    if file.filename == '':
        flash("❌ Chưa chọn file!")
        return redirect("/home")
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        flash("✅ File đã được tải lên!")
        return redirect("/home")
    flash("❌ Loại file không được phép!")
    return redirect("/home")

# Fetch URL (ngăn SSRF)
ALLOWED_DOMAINS = {'example.com', 'api.example.com'}

@app.route("/fetch_url")
def fetch_url():
    url = request.args.get("url")
    if not url:
        return "Missing URL", 400
    parsed_url = urlparse(url)
    if parsed_url.hostname not in ALLOWED_DOMAINS or parsed_url.hostname in {'localhost', '127.0.0.1'}:
        return "URL không được phép!", 403
    try:
        r = requests.get(url, timeout=5, allow_redirects=False)
        response = Response(
            r.content,
            status=r.status_code,
            content_type=r.headers.get('Content-Type', 'text/html')
        )
        return response
    except requests.exceptions.RequestException as e:
        return f"Request failed: {str(e)}", 500

# Đăng ký blueprint admin
app.register_blueprint(admin_bp)

# Chạy ứng dụng
if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(debug=False, host="0.0.0.0", port=port)  # Tắt debug