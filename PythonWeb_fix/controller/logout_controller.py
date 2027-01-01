from flask import session, redirect

def logout_user():
    session.clear()  # Xóa toàn bộ session
    return redirect("/")