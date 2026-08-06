import os
import sys
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from flask import Flask, send_from_directory, jsonify
from flask_cors import CORS
from config import Config
from models import db
from routes.customer_routes import customer_bp
from routes.admin_routes import admin_bp
from database.init_db import init_db

def create_app():
    frontend_folder = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'frontend'))
    app = Flask(__name__, static_folder=frontend_folder, static_url_path='')
    
    app.config.from_object(Config)

    # Enable CORS for cross-origin Netlify <-> Render requests
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # Initialize SQLAlchemy database
    db.init_app(app)

    # Register API Blueprints
    app.register_blueprint(customer_bp)
    app.register_blueprint(admin_bp)

    # Health Check endpoint for Render & Uptime Monitoring
    @app.route('/api/health')
    def health_check():
        return jsonify({
            "status": "healthy",
            "service": "slicestation-backend",
            "version": "1.0.0"
        }), 200

    # Serve Frontend static files for local testing
    @app.route('/')
    def serve_index():
        return send_from_directory(frontend_folder, 'index.html')

    @app.route('/<path:path>')
    def serve_static(path):
        if os.path.exists(os.path.join(frontend_folder, path)):
            return send_from_directory(frontend_folder, path)
        return send_from_directory(frontend_folder, 'index.html')

    @app.teardown_request
    def teardown_request(exception=None):
        if exception:
            db.session.rollback()

    @app.errorhandler(500)
    def internal_server_error(e):
        db.session.rollback()
        return jsonify({"error": "Internal Server Error", "message": str(e)}), 500

    @app.errorhandler(Exception)
    def handle_exception(e):
        db.session.rollback()
        return jsonify({"error": "Server Error", "message": str(e)}), 500

    # Initialize DB & Seed Data
    init_db(app)

    return app


app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
