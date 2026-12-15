
# from flask import Flask
# from routes.students import students_bp

# def create_app():
#     app = Flask(__name__)

#     app.config.from_object("config.DevelopmentConfig")

#     app.register_blueprint(
#         students_bp,
#         url_prefix="/api/students"
#     )

#     return app


from flask import Flask, jsonify
from flask_cors import CORS
from routes.students import students_bp

def create_app():
    app = Flask(__name__)

    app.config.from_object("config.DevelopmentConfig")

    # Enable CORS for frontend
    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": "http://localhost:5001"
            }
        }
    )

    app.register_blueprint(
        students_bp,
        url_prefix="/api/students"
    )

    # JSON error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "Resource not found"}), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({"error": "Method not allowed"}), 405

    return app
