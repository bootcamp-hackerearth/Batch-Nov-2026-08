
from flask import Flask, jsonify, request

app = Flask(__name__)

products = [
    {"id": 1, "name": "Rice", "price": 60},
    {"id": 2, "name": "Sugar", "price": 45},
    {"id": 3, "name": "Milk", "price": 30}
]


@app.route("/")
def home():
    return "Hello, Flask!"


# GET endpoint
@app.route("/products", methods=["GET"])
def get_products():
    return jsonify({
        "status": "success",
        "data": products
    }), 200


# POST endpoint
@app.route("/products", methods=["POST"])
def add_product():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "status": "error",
            "message": "JSON body is required"
        }), 400

    name = data.get("name")
    price = data.get("price")

    if not isinstance(name, str) or not name.strip():
        return jsonify({
            "status": "error",
            "message": "Product name is required"
        }), 400

    if type(price) not in (int, float) or price <= 0:
        return jsonify({
            "status": "error",
            "message": "Price must be a positive number"
        }), 400

    new_product = {
        "id": len(products) + 1,
        "name": name.strip(),
        "price": price
    }

    products.append(new_product)

    return jsonify({
        "status": "success",
        "message": "Product added successfully",
        "data": new_product
    }), 201


if __name__ == "__main__":
    app.run(debug=True)
