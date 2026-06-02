from database.product_db import get_all_products
from database.cart_db import add_to_cart, get_cart, checkout


class API:
    def get_products(self):
        products = get_all_products()
        return [
            {
                "id": p[0],
                "name": p[1],
                "price": p[2],
                "quantity": p[3],
                "category": p[4],
                "image": p[5],
            }
            for p in products
        ]

    def add_cart(self, username, product_id):
        add_to_cart(username, product_id)
        return "OK"

    def get_cart(self, username):
        data = get_cart(username)
        return [
            {
                "cart_id": d[0],
                "product_id": d[1],
                "name": d[2],
                "price": d[3],
                "qty": d[4],
                "image": d[5],
            }
            for d in data
        ]

    def checkout(self, username):
        success, message = checkout(username)
        return {
            "success": success,
            "message": message,
        }