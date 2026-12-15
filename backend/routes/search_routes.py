from fastapi import APIRouter
from typing import Literal
from controllers.search_controller import search_product_controller
from database.product_repository import get_all_products


router = APIRouter()

@router.get("/search")
def search_product(
    q: str,
    category: Literal["electronics", "clothing"]
):
    return search_product_controller(q, category)


@router.get("/products")
def get_products():
    products = get_all_products()

    return {
        "products_found": len(products),
        "products": products
    }
