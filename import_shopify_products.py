from shopify_client import fetch_all_products
from transform import transform_product, transform_variant
from db import get_connection, upsert_product, upsert_variant


def run_import():
    conn = get_connection()
    cursor = conn.cursor()

    # Counters for the final summary report
    stats = {
        "products_retrieved": 0,
        "products_inserted": 0,
        "products_updated": 0,
        "variants_inserted": 0,
        "variants_updated": 0,
        "records_skipped": 0,
        "errors": 0,
    }

    for raw_product in fetch_all_products():
        stats["products_retrieved"] += 1
        product_title = raw_product.get("title", "Unknown product")

        try:
            # Everything for one product (and its variants) happens in
            # a single transaction, so we never leave a half-saved product.
            product_data = transform_product(raw_product)
            product_id, action = upsert_product(cursor, product_data)
            stats[f"products_{action}"] += 1

            variant_edges = raw_product.get("variants", {}).get("edges", [])
            for edge in variant_edges:
                variant_data = transform_variant(edge["node"])
                v_action = upsert_variant(cursor, variant_data, product_id)
                stats[f"variants_{v_action}"] += 1

            conn.commit()

        except Exception as e:
            # One bad product should never stop the whole import.
            # Roll back just this product's partial changes, log it, and move on.
            conn.rollback()
            stats["records_skipped"] += 1
            stats["errors"] += 1
            print(f"  [SKIPPED] '{product_title}' — {type(e).__name__}: {e}")

    cursor.close()
    conn.close()
    print_summary(stats)


def print_summary(stats):
    print("\nImport complete.")
    print(f"Products retrieved:  {stats['products_retrieved']}")
    print(f"Products inserted:   {stats['products_inserted']}")
    print(f"Products updated:    {stats['products_updated']}")
    print(f"Variants inserted:   {stats['variants_inserted']}")
    print(f"Variants updated:    {stats['variants_updated']}")
    print(f"Records skipped:     {stats['records_skipped']}")
    print(f"Errors encountered:  {stats['errors']}")


if __name__ == "__main__":
    run_import()
    
    