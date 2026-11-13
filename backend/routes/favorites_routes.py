
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from controllers.favorites_controller import (
    add_favorite_controller,
    get_favorites_controller,
    remove_favorite_controller
)

from routes.auth_routes import get_current_user

router = APIRouter(prefix="/favorites", tags=["Favorites"])


class FavoriteRequest(BaseModel):
    product_id: int


@router.post("/")
def add_to_favorites(
    request: FavoriteRequest,
    current_user: dict = Depends(get_current_user)
):
    try:
        return add_favorite_controller(
            current_user["id"],
            request.product_id
        )
    except Exception as error:
        raise HTTPException(status_code=400, detail=str(error))


@router.get("/")
def get_favorites(
    current_user: dict = Depends(get_current_user)
):
    return get_favorites_controller(current_user["id"])


@router.delete("/{product_id}")
def delete_favorite(
    product_id: int,
    current_user: dict = Depends(get_current_user)
):
    return remove_favorite_controller(
        current_user["id"],
        product_id
    )
