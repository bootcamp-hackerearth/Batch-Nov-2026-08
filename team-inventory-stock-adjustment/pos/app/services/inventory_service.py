
from ..extensions import db
from ..models import Inventory, StockAdjustment


# Custom exceptions for the API layer
class InventoryNotFoundError(Exception):
    pass


class InsufficientStockError(Exception):
    pass


class InvalidAdjustmentError(Exception):
    pass


def adjust_stock(
    store_id,
    sku_id,
    adjustment_type,
    quantity,
    reason,
    adjusted_by
):
    """
    Increase or decrease inventory stock and record the adjustment.
    """

    try:
        # 1. Validate adjustment type
        if not isinstance(adjustment_type, str):
            raise InvalidAdjustmentError(
                "Adjustment type must be IN or OUT."
            )

        adjustment_type = adjustment_type.upper()

        if adjustment_type not in ("IN", "OUT"):
            raise InvalidAdjustmentError(
                "Adjustment type must be IN or OUT."
            )

        # 2. Validate quantity
        if (
            isinstance(quantity, bool)
            or not isinstance(quantity, int)
            or quantity <= 0
        ):
            raise InvalidAdjustmentError(
                "Quantity must be a positive integer."
            )

        # 3. Validate required fields
        if not store_id or not sku_id:
            raise InvalidAdjustmentError(
                "Store ID and SKU ID are required."
            )

        if not isinstance(reason, str) or not reason.strip():
            raise InvalidAdjustmentError("Reason is required.")

        if not isinstance(adjusted_by, str) or not adjusted_by.strip():
            raise InvalidAdjustmentError("Adjusted by is required.")

        # 4. Find inventory and lock its row
        inventory = (
            Inventory.query
            .filter_by(store_id=store_id, sku_id=sku_id)
            .with_for_update()
            .first()
        )

        if inventory is None:
            raise InventoryNotFoundError(
                "Inventory not found for this store and SKU."
            )

        # 5. Calculate updated stock
        if adjustment_type == "IN":
            inventory.available_quantity += quantity

        else:  # OUT
            if inventory.available_quantity < quantity:
                raise InsufficientStockError(
                    "Insufficient stock available."
                )

            inventory.available_quantity -= quantity

        # 6. Create adjustment history
        adjustment = StockAdjustment(
            inventory_id=inventory.inventory_id,
            adjustment_type=adjustment_type,
            quantity=quantity,
            reason=reason.strip(),
            adjusted_by=adjusted_by.strip()
        )

        db.session.add(adjustment)

        # 7. Save both changes together
        db.session.commit()

        return {
            "inventory_id": inventory.inventory_id,
            "store_id": inventory.store_id,
            "sku_id": inventory.sku_id,
            "adjustment_id": adjustment.adjustment_id,
            "adjustment_type": adjustment.adjustment_type,
            "quantity": adjustment.quantity,
            "available_quantity": inventory.available_quantity
        }

    except Exception:
        db.session.rollback()
        raise
