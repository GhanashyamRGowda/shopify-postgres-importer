import os
import time
import requests
from dotenv import load_dotenv

load_dotenv()

STORE_DOMAIN = os.getenv("SHOPIFY_STORE_DOMAIN")
ACCESS_TOKEN = os.getenv("SHOPIFY_ACCESS_TOKEN")
API_VERSION = os.getenv("SHOPIFY_API_VERSION")

GRAPHQL_URL = f"https://{STORE_DOMAIN}/admin/api/{API_VERSION}/graphql.json"

QUERY = """
query getProducts($cursor: String) {
  products(first: 50, after: $cursor) {
    edges {
      cursor
      node {
        id
        title
        handle
        descriptionHtml
        vendor
        productType
        status
        tags
        createdAt
        updatedAt
        publishedAt
        featuredImage { url }
        variants(first: 100) {
          edges {
            node {
              id
              title
              sku
              barcode
              price
              compareAtPrice
              inventoryQuantity
           image { url }
              inventoryItem {
                measurement {
                  weight {
                    value
                    unit
                  }
                }
              }
            }
          }
        }
      }
    }
    pageInfo { hasNextPage }
  }
}
"""


def run_query(cursor=None):
    """Sends one GraphQL request to Shopify and returns the JSON response."""
    headers = {
        "X-Shopify-Access-Token": ACCESS_TOKEN,
        "Content-Type": "application/json",
    }
    payload = {"query": QUERY, "variables": {"cursor": cursor}}

    response = requests.post(GRAPHQL_URL, json=payload, headers=headers)
    response.raise_for_status()
    data = response.json()

    # Respect Shopify's cost-based rate limiting: if we're running low
    # on available "cost budget", pause briefly before the next request.
    try:
        throttle = data["extensions"]["cost"]["throttleStatus"]
        if throttle["currentlyAvailable"] < throttle["maximumAvailable"] * 0.2:
            time.sleep(1)
    except (KeyError, TypeError):
        pass  # if the field isn't present, just continue normally

    return data


def fetch_all_products():
    """
    Fetches every product from the store, page by page, and yields
    them one at a time (as raw Shopify GraphQL 'node' dictionaries).
    """
    cursor = None
    has_next_page = True

    while has_next_page:
        data = run_query(cursor)

        if "errors" in data:
            raise RuntimeError(f"Shopify API returned errors: {data['errors']}")

        products_data = data["data"]["products"]
        edges = products_data["edges"]

        for edge in edges:
            yield edge["node"]

        has_next_page = products_data["pageInfo"]["hasNextPage"]
        if edges:
            cursor = edges[-1]["cursor"]