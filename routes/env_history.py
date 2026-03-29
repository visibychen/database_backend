# routes/env_history.py

from flask import Blueprint, jsonify
from database.db import get_conn

env_history_bp = Blueprint("env_history", __name__, url_prefix="/api")


@env_history_bp.route("/env/history", methods=["GET"])
def get_env_history():
    """
    返回成都最近 30 天环境数据（来自 agri_env_daily 表）
    """

    conn = get_conn()
    cur = conn.cursor()

    # ✅ 完全对齐你数据库字段的 SQL
    sql = """
        SELECT
            date,
            avg_temp_c,
            avg_humidity,
            soil_moisture,
            light_intensity
        FROM agri_env_daily
        WHERE city = %s
        ORDER BY date ASC
        LIMIT 30
    """
    cur.execute(sql, ("成都",))
    rows = cur.fetchall()

    cur.close()
    conn.close()

    items = []

    for date, temp, humidity, soil, light in rows:
        items.append({
            "date": date.strftime("%Y-%m-%d"),
            "temp": float(temp) if temp is not None else None,
            "humidity": humidity,
            "soilMoisture": soil,
            "lightIntensity": light
        })

    return jsonify({
        "success": True,
        "items": items
    })
