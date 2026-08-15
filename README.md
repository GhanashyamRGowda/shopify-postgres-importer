# Shopify → PostgreSQL Importer

A command-line Python script that imports product and variant data from a Shopify store into PostgreSQL, using the Shopify Admin GraphQL API.

## Setup Instructions

1. Clone this repository
2. Create a virtual environment and activate it:

python3 -m venv venv
source venv/bin/activate

3. Install dependencies:

pip install -r requirements.txt

4. Copy `.env.example` to `.env` and fill in your real Shopify credentials and database URL
5. Create the database and run the schema:

createdb shopify_importer
psql shopify_importer -f schema.sql

## Required Shopify API Permissions

Only `read_products` scope is required (read-only access — this script never modifies the Shopify store).

## Running the Importer

python3 import_shopify_products.py

## Shopify → PostgreSQL Field Mapping

| Shopify field | Database column |
|---|---|
| Product `id` | `products.shopify_product_id` |
| Product `title`, `handle`, `vendor`, `productType`, `status` | matching columns in `products` |
| Product `descriptionHtml` | `products.description` |
| Product `tags` (array) | `products.tags` (comma-joined string) |
| Product `featuredImage.url` | `products.featured_image_url` |
| Variant `id` | `product_variants.shopify_variant_id` |
| Variant `title`, `sku`, `barcode`, `price`, `compareAtPrice`, `inventoryQuantity` | matching columns |
| Variant `inventoryItem.measurement.weight.{value,unit}` | `product_variants.weight`, `weight_unit` |

## Pagination Approach

Uses Shopify's cursor-based GraphQL pagination — fetches 50 products per page, follows `pageInfo.hasNextPage` and the last edge's `cursor` until all products are retrieved.

## Duplicate and Update Handling

Both `products.shopify_product_id` and `product_variants.shopify_variant_id` have `UNIQUE` constraints. Every save uses `INSERT ... ON CONFLICT ... DO UPDATE`, so re-running the importer updates existing records instead of creating duplicates. Verified by running the import twice consecutively (0 new rows created) and by editing a product in Shopify and confirming the change appears in PostgreSQL after re-running.

## Error Handling

Each product (with its variants) is processed inside its own database transaction. If an error occurs while processing one product, that transaction is rolled back, the error is logged with the product title (never any credentials), and the script continues with the next product rather than stopping.

## Rate Limiting

Checks Shopify's GraphQL cost-based throttle status after each request; pauses briefly if available request budget drops below 20%.

## Known Limitations

- Assumes a single-location, single-currency store
- Product descriptions are stored as raw HTML, not stripped to plain text
- Does not currently retry failed API requests automatically (fails fast and logs)

## AI Tools Used

I used Claude as a coding assistant while building this project — for help drafting the GraphQL query, the upsert logic, and troubleshooting a Shopify API error (the `weight` field had moved to `inventoryItem.measurement`). I wrote, ran, and tested every part of the script myself, and can explain how each piece works.