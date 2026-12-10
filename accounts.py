"""Pseudonymous local accounts, revocable server-side sessions and opt-in ranking."""
import hashlib
import os
import re
import secrets
import sqlite3
import time
from contextlib import contextmanager
from flask import Blueprint, current_app, jsonify, request
from werkzeug.security import generate_password_hash, check_password_hash

bp = Blueprint("accounts", __name__, url_prefix="/api/account")
QUESTIONS = {
    "password": 0, "mfa": 1, "phishing": 2, "bank": 0,
    "privacy": 1, "updates": 2, "identity": 0, "recovery": 1,
    "backup": 2, "wifi": 1, "devices": 0, "report": 2
}
COOKIE = "wiqaya_session"
TTL = 8 * 3600
DUMMY_PASSWORD_HASH = generate_password_hash(secrets.token_urlsafe(32))

@contextmanager
def db():
    conn = sqlite3.connect(current_app.config["ACCOUNT_DB"], timeout=5)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, alias TEXT NOT NULL UNIQUE COLLATE NOCASE, password TEXT NOT NULL, public INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, expiry INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS achievements(user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, lesson TEXT NOT NULL, PRIMARY KEY(user_id,lesson));
        """)
        yield conn
        conn.commit()
    finally:
        conn.close()

def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()

def user(conn):
    token = request.cookies.get(COOKIE, "")
    if not re.fullmatch(r"[A-Za-z0-9_-]{43}",token):
        return None
    return conn.execute("SELECT users.* FROM users JOIN sessions ON users.id=sessions.user_id WHERE sessions.token=? AND expiry>?", (digest(token),int(time.time()))).fetchone()

def payload():
    data = request.get_json(silent=True)
    return data if isinstance(data,dict) else {}

def issue(conn,uid):
    token=secrets.token_urlsafe(32)
    conn.execute("DELETE FROM sessions WHERE expiry<=?",(int(time.time()),))
    previous=request.cookies.get(COOKIE,"")
    if previous:
        conn.execute("DELETE FROM sessions WHERE token=?",(digest(previous),))
    conn.execute("INSERT INTO sessions VALUES(?,?,?)",(digest(token),uid,int(time.time())+TTL))
    response=jsonify(ok=True)
    response.set_cookie(COOKIE,token,max_age=TTL,httponly=True,samesite="Strict",secure=current_app.config["ACCOUNT_SECURE_COOKIE"],path="/")
    return response

@bp.before_request
def guard():
    if request.method=="POST":
        # Cross-site forms cannot supply this header; no CORS is enabled.
        if not request.is_json or request.headers.get("X-WIQAYA-Request")!="1":
            return jsonify(error="invalid_request"),403
        if request.headers.get("Sec-Fetch-Site")=="cross-site":
            return jsonify(error="invalid_request"),403

@bp.post("/register")
def register():
    data=payload();alias=data.get("alias");password=data.get("password")
    if not isinstance(alias,str) or not re.fullmatch(r"[A-Za-z0-9_-]{3,24}",alias) or not isinstance(password,str) or not 12<=len(password)<=128:
        return jsonify(error="invalid_credentials"),400
    with db() as conn:
        try:
            uid=conn.execute("INSERT INTO users(alias,password) VALUES(?,?)",(alias,generate_password_hash(password))).lastrowid
        except sqlite3.IntegrityError:
            return jsonify(error="registration_failed"),409
        return issue(conn,uid)

@bp.post("/login")
def login():
    data=payload();alias=data.get("alias");password=data.get("password")
    if not isinstance(alias,str) or len(alias)>24 or not isinstance(password,str) or len(password)>128:
        return jsonify(error="invalid_credentials"),401
    with db() as conn:
        row=conn.execute("SELECT * FROM users WHERE alias=?",(alias,)).fetchone()
        valid=check_password_hash(row["password"] if row else DUMMY_PASSWORD_HASH,password)
        if not row or not valid:
            return jsonify(error="invalid_credentials"),401
        return issue(conn,row["id"])

@bp.get("/me")
def me():
    with db() as conn:
        row=user(conn)
        if not row:return jsonify(account=None)
        done=[r[0] for r in conn.execute("SELECT lesson FROM achievements WHERE user_id=? ORDER BY lesson",(row["id"],))]
        return jsonify(account={"alias":row["alias"],"public":bool(row["public"]),"completed":done,"points":len(done)*100})

@bp.post("/answer")
def answer():
    data=payload();lesson=data.get("lesson");choice=data.get("choice")
    if not isinstance(lesson,str) or lesson not in QUESTIONS or type(choice) is not int or not 0<=choice<=2:
        return jsonify(error="invalid_answer"),400
    with db() as conn:
        row=user(conn)
        if not row:return jsonify(error="login_required"),401
        correct=QUESTIONS[lesson]==choice
        if correct:conn.execute("INSERT OR IGNORE INTO achievements VALUES(?,?)",(row["id"],lesson))
        return jsonify(correct=correct)

@bp.post("/visibility")
def visibility():
    value=payload().get("public")
    if type(value) is not bool:return jsonify(error="invalid_request"),400
    with db() as conn:
        row=user(conn)
        if not row:return jsonify(error="login_required"),401
        conn.execute("UPDATE users SET public=? WHERE id=?",(int(value),row["id"]))
        return jsonify(ok=True)

@bp.get("/leaderboard")
def leaderboard():
    with db() as conn:
        rows=conn.execute("SELECT alias,COUNT(lesson)*100 AS points FROM users LEFT JOIN achievements ON users.id=achievements.user_id WHERE public=1 GROUP BY users.id ORDER BY points DESC,alias COLLATE NOCASE LIMIT 50").fetchall()
        return jsonify(entries=[dict(r) for r in rows])

@bp.post("/logout")
def logout():
    with db() as conn:
        conn.execute("DELETE FROM sessions WHERE token=?",(digest(request.cookies.get(COOKIE,"")),))
    response=jsonify(ok=True);response.delete_cookie(COOKIE,path="/",secure=current_app.config["ACCOUNT_SECURE_COOKIE"],httponly=True,samesite="Strict");return response

@bp.get("/export")
def export_account():
    with db() as conn:
        row=user(conn)
        if not row:return jsonify(error="login_required"),401
        done=[r[0] for r in conn.execute("SELECT lesson FROM achievements WHERE user_id=? ORDER BY lesson",(row["id"],))]
        response=jsonify(alias=row["alias"],public=bool(row["public"]),completed=done,points=len(done)*100)
        response.headers["Content-Disposition"]="attachment; filename=wiqaya-account.json"
        return response

@bp.post("/password")
def change_password():
    data=payload();old=data.get("current_password");new=data.get("new_password")
    if not isinstance(old,str) or len(old)>128 or not isinstance(new,str) or not 12<=len(new)<=128 or old==new:
        return jsonify(error="invalid_credentials"),400
    with db() as conn:
        row=user(conn)
        if not row or not check_password_hash(row["password"],old):
            return jsonify(error="invalid_credentials"),401
        changed=conn.execute("UPDATE users SET password=? WHERE id=? AND password=?",(generate_password_hash(new),row["id"],row["password"])).rowcount
        if changed!=1:return jsonify(error="invalid_credentials"),401
        conn.execute("DELETE FROM sessions WHERE user_id=?",(row["id"],))
        return issue(conn,row["id"])

@bp.post("/delete")
def delete():
    password=payload().get("password")
    if not isinstance(password,str) or len(password)>128:return jsonify(error="invalid_credentials"),400
    with db() as conn:
        row=user(conn)
        if not row or not check_password_hash(row["password"],password):return jsonify(error="invalid_credentials"),401
        conn.execute("DELETE FROM users WHERE id=?",(row["id"],))
    response=jsonify(ok=True);response.delete_cookie(COOKIE,path="/",secure=current_app.config["ACCOUNT_SECURE_COOKIE"],httponly=True,samesite="Strict");return response
