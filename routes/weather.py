# routes/weather.py

from flask import Blueprint, jsonify
import requests
import os

weather_bp = Blueprint("weather", __name__, url_prefix="/api")

QWEATHER_HOST = "https://ng3md96yxq.re.qweatherapi.com"
CHENGDU_LOCATION = "101270101"
QWEATHER_KEY = os.getenv("QWEATHER_KEY", "5499035494674260a35727750d8a51d5")

# ====== 估算土壤湿度 ======
def estimate_soil_moisture(humidity: str | None, text: str | None) -> int | None:
    if humidity is None:
        return None

    try:
        h = int(humidity)
    except ValueError:
        return None

    text = text or ""

    if any(k in text for k in ("雨", "雪", "雷阵雨")):
        base = 80
    elif any(k in text for k in ("阴", "多云", "雾", "霾")):
        base = 60
    else:
        base = 45

    value = (h + base) // 2
    value = max(30, min(value, 95))
    return value


# ====== 估算光照强度 ======
def estimate_light_intensity(text: str | None, obs_time: str | None) -> int | None:
    if obs_time is None:
        return None

    text = text or ""

    try:
        hour = int(obs_time[11:13])  # "2025-12-06T17:51+08:00" -> 17
    except Exception:
        return None

    if hour < 6 or hour >= 19:
        time_factor = 0.1
    elif hour < 9 or hour >= 17:
        time_factor = 0.4
    elif hour < 11 or hour >= 15:
        time_factor = 0.7
    else:
        time_factor = 1.0

    if "晴" in text:
        weather_factor = 1.0
    elif "多云" in text or "阴" in text:
        weather_factor = 0.6
    else:
        weather_factor = 0.3

    max_lux = 1500
    value = int(max_lux * time_factor * weather_factor)
    return value


@weather_bp.route("/weather/now", methods=["GET"])
def get_chengdu_weather():
    """
    获取成都当前天气，并转换成前端好用的格式
    """
    url = f"{QWEATHER_HOST}/v7/weather/now"
    params = {
        "location": CHENGDU_LOCATION,
        "key": QWEATHER_KEY,
    }

    try:
        resp = requests.get(url, params=params, timeout=5)
        data = resp.json()

        if data.get("code") != "200":
            return jsonify({
                "success": False,
                "message": "QWeather API error",
                "qweather": data
            }), 502

        now = data.get("now", {})

        # ★★★ 新增：先用“现在天气”估算土壤湿度和光照强度
        soil_moisture = estimate_soil_moisture(
            now.get("humidity"),      # 空气湿度
            now.get("text")           # 天气现象文字，比如“阴”“多云”“小雨”
        )
        light_intensity = estimate_light_intensity(
            now.get("text"),
            now.get("obsTime")        # 观测时间，用来判断大概几点钟
        )

        # 7. 只挑前端需要的字段返回
        result = {
            "success": True,
            "city": "成都",
            "updateTime": data.get("updateTime"),
            "temp": now.get("temp"),          # 温度（℃）
            "humidity": now.get("humidity"),  # 相对湿度（%）
            "windSpeed": now.get("windSpeed"),
            "windDir": now.get("windDir"),
            "text": now.get("text"),          # 天气现象文字

            # ★★★ 修改：这里把估算出的数值塞进去，而不是 None
            "soilMoisture": soil_moisture,        # 估算土壤湿度（%）
            "lightIntensity": light_intensity,    # 估算光照强度（Lux）
        }

        return jsonify(result)

    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Server error: {e}"
        }), 500
