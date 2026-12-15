from flask import Flask, jsonify, request

from flask_cors import CORS


app=Flask(__name__)
CORS(app, origins=['http://localhost:5000'])


students={1:{"no":1, "name":"abel"},2:{"no":2, "name":"susan"}}

@app.errorhandler(404)
def return_404():
    return jsonify({"message":"page not found"})


@app.route("/",methods=["GET"])
def index():
    return jsonify({"students": students}),200

@app.route("/students/<int:id>",methods=["GET","POST"])
def get_student(id):
    if request.method=="GET":
        if id not in students:
            return jsonify({"message":"student not found"}),404
        return jsonify({"student": students[id]})
    elif request.method=="POST":
        if request.data=={}:
            return jsonify({"message":"no data sent"}),400
        data=request.get_json()
        if "name" not in data:
            return jsonify({"message":"name is required"}),400
        new_id=max(students.keys())+1
        students[new_id]={"no":new_id,"name":data["name"]}
        return jsonify({"message":"student created","student":students[new_id]}),201
        



\

if __name__=="__main__":
    app.run(debug=True)