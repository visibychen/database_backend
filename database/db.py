import ksycopg2

DB_CONFIG = {
    "host": "localhost",
    "port": 54321,
    "dbname": "smart_agri",
    "user": "system",       # ← 查出来是啥就写啥
    "password": "Cyh@0419"  # ← 在你电脑上填真实密码
}


def get_conn():
    conn = ksycopg2.connect(
        host=DB_CONFIG["host"],
        port=DB_CONFIG["port"],
        dbname=DB_CONFIG["dbname"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
    )
    return conn
