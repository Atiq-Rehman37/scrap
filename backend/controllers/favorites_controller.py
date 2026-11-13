
from database.favorites_repository import (
    add_favorite,
    get_user_favorites,
    remove_favorite
)


def add_favorite_controller(user_id, product_id):
    added = add_favorite(user_id, product_id)

    if not added:
        return {
            "message": "Product is already in your favorites",
            "status": "already_exists"
        }

    return {
        "message": "Product added to favorites successfully",
        "status": "success"
    }


def get_favorites_controller(user_id):
    favorites = get_user_favorites(user_id)

    return {
        "favorites_found": len(favorites),
        "favorites": favorites
    }


def remove_favorite_controller(user_id, product_id):
    removed = remove_favorite(user_id, product_id)

    if not removed:
        return {
            "message": "Favorite not found",
            "status": "not_found"
        }

    return {
        "message": "Product removed from favorites successfully",
        "status": "success"
    }
