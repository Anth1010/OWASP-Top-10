from flask import Flask, render_template, request,Response, redirect, session, get_flashed_messages
import requests  # Thêm cho A10: SSRF
import pickle  # Thêm cho A06: Vulnerable Components
import base64  # Thêm để giải mã base64 trong /load_data
from flask import Flask, session
from flask_session import Session

from flask.sessions import SecureCookieSessionInterface
from flask import session

from controller.regis_controller import register_user
from controller.login_controller import login_user
from database.mysqlconnection import connect_db
from controller.home_controller import homepage
from controller.logout_controller import logout_user
from model.task_model import TaskModel
from utils.auth import login_required
from controller.task_controller import task_page, add_task, delete_task, update_task, toggle_status
from controller.admin_controller import admin_bp

app = Flask(__name__, static_folder="view/static", template_folder="view/templates")
app.secret_key = "supersecretkey"  # ❌ A07: Authentication Failures - Secret key yếu

class SimpleSecureCookieSessionInterface(SecureCookieSessionInterface):
    def get_signing_serializer(self, app):
        return super().get_signing_serializer(app)



# Cấu hình Flask-Session
app.config['SESSION_TYPE'] = 'filesystem'  # Lưu session trên filesystem tạm
app.config['SESSION_PERMANENT'] = False
Session(app)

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

# Xóa task (bỏ login_required để minh họa A01)
@app.route("/home/task/delete/<int:task_id>", methods=["POST"])
# ❌ Bỏ @login_required để test A01: Broken Access Control
def task_delete(task_id):
    return delete_task(task_id)

# Chuyển đổi trạng thái task
@app.route("/home/task/toggle", methods=["POST"])
def task_toggle():
    return toggle_status()

# Đổi mật khẩu (lỗ hổng A04)
@app.route("/change_password", methods=["POST"])
def change_password():
    # ❌ Thêm lỗ hổng A04: Insecure Design - Không xác thực
    username = request.form["username"]
    new_password = request.form["password"]
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(f"UPDATE users SET password = '{new_password}' WHERE username = '{username}'")
    conn.commit()
    conn.close()
    return "Password changed!"

# Lộ thông tin cấu hình (lỗ hổng A05)
@app.route("/config")
def show_config():
    # ❌ Thêm lỗ hổng A05: Security Misconfiguration - Lộ thông tin cấu hình
    return {"db_user": "root", "db_password": "251108", "host": "localhost"}

# Dùng pickle không an toàn (lỗ hổng A06)
@app.route("/load_data", methods=["POST"])
def load_data():
    # ❌ Thêm lỗ hổng A06: Vulnerable Components - Dùng pickle
    data = request.form["data"]
    # Giải mã base64 thành bytes trước khi deserialize
    decoded_data = base64.b64decode(data)
    obj = pickle.loads(decoded_data)
    return str(obj)

# Lộ session ID (lỗ hổng A07)
@app.route("/get_session")
def get_session():
    serializer = SimpleSecureCookieSessionInterface().get_signing_serializer(app)
    
    # ✅ Tạo session_data từ dữ liệu thực tế đang có trong session
    session_data = dict(session)
    
    # Serialize dữ liệu hiện tại thành session cookie
    session_cookie = serializer.dumps(session_data)

    return {"session_cookie": session_cookie}

# Upload file không kiểm tra (lỗ hổng A08)
@app.route("/upload", methods=["POST"])
def upload_file():
    # ❌ Thêm lỗ hổng A08: Software and Data Integrity Failures - Không kiểm tra file
    file = request.files["file"]
    file.save(f"uploads/{file.filename}")
    return "File uploaded!"

# SSRF (lỗ hổng A10)

@app.route("/fetch_url")
def fetch_url():
    url = request.args.get("url")

    if not url:
        return "Missing URL", 400

    try:
        # Gửi request đến URL
        r = requests.get(url, timeout=5, allow_redirects=True)

        # Trả lại body + status code + headers cơ bản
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

# Chạy ứng dụng với debug=True
if __name__ == "__main__":
    from os import getenv
    port = int(getenv("PORT", 5000))
    app.run(debug=True, host="0.0.0.0", port=port)  # ❌ A05: Debug=True trong production