# Sample order details for testing
ORDERS = {
    "ORD101": "Shipped",
    "ORD102": "Delivered",
    "ORD103": "Processing"
}


# Check the current status of an order
def lookup_order_status(order_id):

    # Search for the order in the dictionary
    status = ORDERS.get(order_id)

    if status:
        return f"Order {order_id} status: {status}"

    return "Order not found"


# Check whether the ticket category is valid
def policy_check(category):

    allowed_categories = [
        "billing",
        "bug",
        "access",
        "other"
    ]

    # Return True if the category is valid
    return category in allowed_categories