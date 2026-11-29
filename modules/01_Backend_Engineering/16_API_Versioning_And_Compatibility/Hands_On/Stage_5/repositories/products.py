class ProductRepository:
    
    def __init__(self):
        self.products = {
            1:{
                "id": 101,
                "name": "Monitor",
                "price": 999.99,
                "category": "Electronics",
                "stock": 3,
            },
            2:{
                "id": 102,
                "name": "Keyboard",
                "price": 99.99,
                "category": "Electronics",
                "stock": 6,
                "discount_percentage": 20
            },
            3:{
                "id": 103,
                "name": "Mouse",
                "price": 9.99,
                "category": "Electronics",
                "stock": 6
            }
        }
        

    def get_product(self,product_id: int):
        for product in self.products.values():
            if product["id"] == product_id:
                return product
        return None

    def backfill_missing_discounts(self):
        product_updated = 0
        for product in self.products.values():
            if "discount_percentage" not in product:
                product["discount_percentage"] = 0
                product_updated +=1
        print(f"total product updated {product_updated}")