import sys, os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from flask import Flask, render_template, jsonify
import config
from database import init_db

app = Flask(__name__)
app.config.from_object(config)
app.secret_key = config.SECRET_KEY

# Register blueprints
from routes.view_routes import views_bp
from routes.auth_routes import auth_bp
from routes.api_routes import api_bp
from routes.benefit_routes import benefits_bp

app.register_blueprint(views_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(api_bp)
app.register_blueprint(benefits_bp)

@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404

@app.errorhandler(500)
def server_error(e):
    return render_template("500.html"), 500

if __name__ == "__main__":
    init_db()
    print("============================================================")
    print("SMARTFARM 360 - AGRICULTURAL INTELLIGENCE PLATFORM (v2)")
    print(f"Starting server on http://127.0.0.1:{config.PORT}")
    print("============================================================")
    app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG)
