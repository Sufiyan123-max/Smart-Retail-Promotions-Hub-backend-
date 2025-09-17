import random
from db import SessionLocal
from models import Product

PLACEHOLDER = "https://via.placeholder.com/300x300.png?text={name}"

products = [
    ("P{:03d}".format(i), name)
    for i, name in enumerate([
        "Blue T-shirt",
        "Wireless Mouse",
        "Water Bottle",
        "Running Shoes",
        "Bluetooth Speaker",
        "Leather Wallet",
        "Sunglasses",
        "Backpack",
        "Coffee Mug",
        "Desk Lamp",
    ], start=1)
]


def seed_products():
    db = SessionLocal()
    try:
        for sku, name in products:
            price = round(random.uniform(5, 200), 2)
            image = PLACEHOLDER.format(name=name.replace(' ', '+'))
            p = Product(sku=sku, product_name=name, price=price, image_url=image)
            db.add(p)
        db.commit()
        print("Inserted {} products".format(len(products)))
    except Exception as e:
        db.rollback()
        print("Error seeding products:", e)
    finally:
        db.close()

if __name__ == "__main__":
    seed_products()
