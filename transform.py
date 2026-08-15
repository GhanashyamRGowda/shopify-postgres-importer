def extract_numeric_id(gid):
    """
    Shopify IDs look like 'gid://shopify/Product/15287034609917'.
    We just want the number at the end for our database.
    """
    if gid is None:
        return None
    return int(gid.rsplit("/", 1)[-1])


def transform_product(node):
    """Converts one raw Shopify product node into a dict ready for the database."""
    featured_image = node.get("featuredImage") or {}
    tags = node.get("tags") or []

    return {
        "shopify_product_id": extract_numeric_id(node["id"]),
        "title": node.get("title"),
        "handle": node.get("handle"),
        "description": node.get("descriptionHtml") or None,
        "vendor": node.get("vendor"),
        "product_type": node.get("productType"),
        "status": node.get("status"),
        "tags": ", ".join(tags) if tags else None,
        "featured_image_url": featured_image.get("url"),
        "shopify_created_at": node.get("createdAt"),
        "shopify_updated_at": node.get("updatedAt"),
        "shopify_published_at": node.get("publishedAt"),
    }


def transform_variant(node):
    """Converts one raw Shopify variant node into a dict ready for the database."""
    image = node.get("image") or {}

    weight_value = None
    weight_unit = None
    inventory_item = node.get("inventoryItem") or {}
    measurement = inventory_item.get("measurement") or {}
    weight = measurement.get("weight")
    if weight:
        weight_value = weight.get("value")
        weight_unit = weight.get("unit")

    price = node.get("price")
    compare_at_price = node.get("compareAtPrice")

    return {
        "shopify_variant_id": extract_numeric_id(node["id"]),
        "title": node.get("title"),
        "sku": node.get("sku") or None,
        "barcode": node.get("barcode") or None,
        "price": float(price) if price is not None else None,
        "compare_at_price": float(compare_at_price) if compare_at_price is not None else None,
        "inventory_quantity": node.get("inventoryQuantity"),
        "weight": weight_value,
        "weight_unit": weight_unit,
        "image_url": image.get("url"),
    }