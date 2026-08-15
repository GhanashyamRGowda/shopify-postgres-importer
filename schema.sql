CREATE TABLE IF NOT EXISTS products (
    id                    SERIAL PRIMARY KEY,
    shopify_product_id    BIGINT UNIQUE NOT NULL,
    title                 TEXT,
    handle                TEXT,
    description           TEXT,
    vendor                TEXT,
    product_type          TEXT,
    status                TEXT,
    tags                  TEXT,
    featured_image_url    TEXT,
    shopify_created_at    TIMESTAMP,
    shopify_updated_at    TIMESTAMP,
    shopify_published_at  TIMESTAMP,
    created_at            TIMESTAMP NOT NULL DEFAULT now(),
    updated_at            TIMESTAMP NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS product_variants (
    id                    SERIAL PRIMARY KEY,
    shopify_variant_id    BIGINT UNIQUE NOT NULL,
    product_id            INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    title                 TEXT,
    sku                   TEXT,
    barcode               TEXT,
    price                 NUMERIC(10,2),
    compare_at_price      NUMERIC(10,2),
    inventory_quantity    INTEGER,
    weight                NUMERIC,
    weight_unit           TEXT,
    image_url             TEXT,
    created_at            TIMESTAMP NOT NULL DEFAULT now(),
    updated_at            TIMESTAMP NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_variants_product_id ON product_variants(product_id);