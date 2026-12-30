import os
from flask import Flask, Blueprint, jsonify


students_bp=Blueprint("students", __name__, url_prefix='/api/students')
students={1:{"no":1, "name":"abel"},2:{"no":2, "name":"susan"}}
@students_bp.route("",methods=["GET"])
def list_students():
    return jsonify({"students": students}),200

@students_bp.route("/<int:id>")
def get_student(id):
    if id not in students:
        return jsonify({"message":"student not found"}),404
    return jsonify({"student": students[id]})

class DevConfig:
    DEBUG=True
    APP_NAME=os.getenv("APP_NAME", "students-api")

def create_app():
    app=Flask(__name__)
    app.config.from_object(DevConfig)
    app.register_blueprint(students_bp)
    return app

if __name__=="__main__":
    create_app().run()