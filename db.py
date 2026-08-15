import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    """Opens a connection to our PostgreSQL database using the URL from .env"""
    return psycopg2.connect(os.getenv("DATABASE_URL"))


def upsert_product(cursor, product):
    """
    Inserts a product, or updates it if it already exists
    (matched by shopify_product_id). Returns 'inserted' or 'updated'.
    """
    cursor.execute("SELECT id FROM products WHERE shopify_product_id = %s",
                   (product["shopify_product_id"],))
    existing = cursor.fetchone()

    cursor.execute("""
        INSERT INTO products (
            shopify_product_id, title, handle, description, vendor,
            product_type, status, tags, featured_image_url,
            shopify_created_at, shopify_updated_at, shopify_published_at,
            updated_at
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, now())
        ON CONFLICT (shopify_product_id)
        DO UPDATE SET
            title = EXCLUDED.title,
            handle = EXCLUDED.handle,
            description = EXCLUDED.description,
            vendor = EXCLUDED.vendor,
            product_type = EXCLUDED.product_type,
            status = EXCLUDED.status,
            tags = EXCLUDED.tags,
            featured_image_url = EXCLUDED.featured_image_url,
            shopify_updated_at = EXCLUDED.shopify_updated_at,
            updated_at = now()
        RETURNING id
    """, (
        product["shopify_product_id"], product["title"], product["handle"],
        product["description"], product["vendor"], product["product_type"],
        product["status"], product["tags"], product["featured_image_url"],
        product["shopify_created_at"], product["shopify_updated_at"],
        product["shopify_published_at"],
    ))
    row = cursor.fetchone()
    action = "updated" if existing else "inserted"
    return row[0], action


def upsert_variant(cursor, variant, product_id):
    """
    Inserts a variant, or updates it if it already exists
    (matched by shopify_variant_id). Returns 'inserted' or 'updated'.
    """
    cursor.execute("SELECT id FROM product_variants WHERE shopify_variant_id = %s",
                   (variant["shopify_variant_id"],))
    existing = cursor.fetchone()

    cursor.execute("""
        INSERT INTO product_variants (
            shopify_variant_id, product_id, title, sku, barcode,
            price, compare_at_price, inventory_quantity, weight,
            weight_unit, image_url, updated_at
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, now())
        ON CONFLICT (shopify_variant_id)
        DO UPDATE SET
            title = EXCLUDED.title,
            sku = EXCLUDED.sku,
            barcode = EXCLUDED.barcode,
            price = EXCLUDED.price,
            compare_at_price = EXCLUDED.compare_at_price,
            inventory_quantity = EXCLUDED.inventory_quantity,
            weight = EXCLUDED.weight,
            weight_unit = EXCLUDED.weight_unit,
            image_url = EXCLUDED.image_url,
            updated_at = now()
    """, (
        variant["shopify_variant_id"], product_id, variant["title"],
        variant["sku"], variant["barcode"], variant["price"],
        variant["compare_at_price"], variant["inventory_quantity"],
        variant["weight"], variant["weight_unit"], variant["image_url"],
    ))
    action = "updated" if existing else "inserted"
    return action