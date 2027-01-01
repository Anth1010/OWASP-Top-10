from flask import session, redirect, render_template
from utils.auth import login_required

@login_required
def homepage():
    return render_template("home.html", username=session["user"])