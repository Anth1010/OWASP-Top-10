from flask import session, redirect, render_template

def homepage():
    if "user" in session:
        return render_template("home.html", username=session["user"])
    return redirect("/")