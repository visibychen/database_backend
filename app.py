print("program started")   # ← 测试用打印

from flask import Flask
from flask_cors import CORS


def create_app():
    app = Flask(__name__)
    CORS(app)  # 允许前端跨域访问

    from routes.auth import auth_bp
    from routes.weather import weather_bp
    from routes.env_history import env_history_bp
    app.register_blueprint(env_history_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(weather_bp)


    @app.route("/ping")
    def ping():
        return {"msg": "backend ok"}

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
