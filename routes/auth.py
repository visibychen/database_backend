from flask import Blueprint, request, jsonify
from database.db import get_conn
import bcrypt

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"success": False, "message": "用户名和密码不能为空"}), 400

    try:
        conn = get_conn()
        cur = conn.cursor()

        sql = "SELECT id, username, password FROM users WHERE username = %s"
        cur.execute(sql, (username,))
        row = cur.fetchone()

        cur.close()
        conn.close()

        if row is None:
            return jsonify({"success": False, "message": "用户不存在"}), 401

        user_id, db_username, db_password = row

        # 使用 bcrypt 校验密码
        if bcrypt.checkpw(password.encode("utf-8"), db_password.encode("utf-8")):
            return jsonify({
                "success": True,
                "message": "登录成功（数据库 + 加密验证）",
                "user": {
                    "id": user_id,
                    "username": db_username
                }
            })
        else:
            return jsonify({"success": False, "message": "密码错误"}), 401

    except Exception as e:
        print("login error:", e)
        return jsonify({"success": False, "message": "服务器内部错误"}), 500

@auth_bp.route("/register", methods=["POST"])
def register():
    """
    注册接口：用户名 + 邮箱 + 密码
    """
    data = request.get_json() or {}
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    if not username or not email or not password:
        return jsonify({"success": False, "message": "用户名、邮箱和密码不能为空"}), 400

    if "@" not in email:
        return jsonify({"success": False, "message": "邮箱格式不正确"}), 400

    if len(username) < 3:
        return jsonify({"success": False, "message": "用户名至少 3 个字符"}), 400
    if len(password) < 6:
        return jsonify({"success": False, "message": "密码至少 6 个字符"}), 400

    try:
        conn = get_conn()
        cur = conn.cursor()

        # 1. 查重：用户名或邮箱是否已存在
        check_sql = "SELECT 1 FROM users WHERE username = %s OR email = %s"
        cur.execute(check_sql, (username, email))
        if cur.fetchone() is not None:
            cur.close()
            conn.close()
            return jsonify({"success": False, "message": "用户名或邮箱已被注册"}), 409

        # 2. 加密密码
        hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
        hashed_str = hashed.decode("utf-8")

        # 3. 插入新用户
        insert_sql = """
            INSERT INTO users (username, email, password, created_at)
            VALUES (%s, %s, %s, NOW())
            RETURNING id, username, email
        """
        cur.execute(insert_sql, (username, email, hashed_str))
        new_id, new_username, new_email = cur.fetchone()

        conn.commit()
        cur.close()
        conn.close()

        return jsonify({
            "success": True,
            "message": "注册成功",
            "user": {
                "id": new_id,
                "username": new_username,
                "email": new_email
            }
        }), 201

    except Exception as e:
        print("register error:", e)
        return jsonify({"success": False, "message": "服务器内部错误"}), 500