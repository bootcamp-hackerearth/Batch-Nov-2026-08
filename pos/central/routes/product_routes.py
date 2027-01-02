
from flask import Blueprint, jsonify

from pos.central.models import Product


product_bp = Blueprint(
    "products",
    __name__,
    url_prefix="/api/v1/products"
)


def product_response(product):
    return {
        "sku_id": product.sku_id,
        "product_name": product.product_name,
        "unit_price": str(product.unit_price),
        "tax_rate": product.tax_rate,
        "is_active": product.is_active
    }


# GET /api/v1/products
@product_bp.get("")
def get_products():

    products = (
        Product.query
        .filter_by(is_active=True)
        .order_by(Product.product_name)
        .all()
    )

    return jsonify([
        product_response(product)
        for product in products
    ]), 200


# GET /api/v1/products/<sku_id>
@product_bp.get("/<sku_id>")
def get_product(sku_id):

    product = Product.query.filter_by(
        sku_id=sku_id,
        is_active=True
    ).first()

    if product is None:
        return jsonify({
            "error": "Product not found"
        }), 404

    return jsonify(product_response(product)), 200
