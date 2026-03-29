import bcrypt
from database.db import get_conn


def create_user(username: str, raw_password: str):
    # 1. 生成哈希
    hashed = bcrypt.hashpw(raw_password.encode("utf-8"), bcrypt.gensalt())
    hashed_str = hashed.decode("utf-8")

    conn = get_conn()
    cur = conn.cursor()

    sql = """
    INSERT INTO users (username, password, created_at)
    VALUES (%s, %s, NOW())
    """
    cur.execute(sql, (username, hashed_str))
    conn.commit()

    cur.close()
    conn.close()
    print(f"用户 {username} 创建完成，密码已加密存储。")


if __name__ == "__main__":
    # 这里你可以改成任何你想要的密码
    create_user("admin", "123456")
