from flask import Blueprint, jsonify, request
from pos.app.services.inventory_service import (InventoryNotFoundError, InsufficientStockError, InvalidAdjustmentError, adjust_stock)


inventory_bp=Blueprint('inventory',__name__, url_prefix='/api/v1/inventory')


@inventory_bp.route("/stock-adjustments", methods=["POST"])
def stock_adjustment():

    data=request.get_json(silent=True)
    if not isinstance(data,dict):
        return jsonify({"error": "invalid json body"}),400

    try:
        result=adjust_stock(
                    store_id=data.get('store_id'),
                    sku_id=data.get('sku_id'),
                    adjustment_type=data.get('adjustment_type'),
                    quantity=data.get('quantity'),
                    reason=data.get('reason'),
                    adjusted_by=data.get('adjusted_by'),)

    except InvalidAdjustmentError as err:
        return jsonify({"error":str(err)}), 400
    
    except InventoryNotFoundError as err:
        return jsonify({"error":str(err)}), 404
    except InsufficientStockError as err:
        return jsonify({"error":str(err)}) , 422
    except Exception:
        return jsonify({"error":"its a server error, dont mind"}), 500

    return jsonify(result), 200
    

