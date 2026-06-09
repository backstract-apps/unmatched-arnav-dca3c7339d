from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Brands(BaseModel):
    name: str
    description: Optional[str]=None
    logo_url: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadBrands(BaseModel):
    name: str
    description: Optional[str]=None
    logo_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CartItems(BaseModel):
    user_id: Optional[Union[int, float]]=None
    session_id: Optional[str]=None
    product_id: int
    quantity: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCartItems(BaseModel):
    user_id: Optional[Union[int, float]]=None
    session_id: Optional[str]=None
    product_id: int
    quantity: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Categories(BaseModel):
    name: str
    parent_category_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadCategories(BaseModel):
    name: str
    parent_category_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CollectionProducts(BaseModel):
    collection_id: int
    product_id: int
    sort_order: Optional[Union[int, float]]=None


class ReadCollectionProducts(BaseModel):
    collection_id: int
    product_id: int
    sort_order: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class CuratedCollections(BaseModel):
    title: str
    description: Optional[str]=None
    slug: str
    cover_image_url: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadCuratedCollections(BaseModel):
    title: str
    description: Optional[str]=None
    slug: str
    cover_image_url: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DiscountCodes(BaseModel):
    code: str
    description: Optional[str]=None
    discount_type: str
    discount_value: float
    min_order_amount: Optional[float]=None
    max_uses: Optional[Union[int, float]]=None
    times_used: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    expires_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadDiscountCodes(BaseModel):
    code: str
    description: Optional[str]=None
    discount_type: str
    discount_value: float
    min_order_amount: Optional[float]=None
    max_uses: Optional[Union[int, float]]=None
    times_used: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    expires_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class OrderItems(BaseModel):
    order_id: int
    product_id: int
    quantity: int
    unit_price: float


class ReadOrderItems(BaseModel):
    order_id: int
    product_id: int
    quantity: int
    unit_price: float
    class Config:
        from_attributes = True


class Orders(BaseModel):
    user_id: Optional[Union[int, float]]=None
    guest_email: Optional[str]=None
    total_amount: float
    discount_code: Optional[str]=None
    discount_amount: Optional[float]=None
    shipping_address: str
    payment_method: Optional[str]=None
    status: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadOrders(BaseModel):
    user_id: Optional[Union[int, float]]=None
    guest_email: Optional[str]=None
    total_amount: float
    discount_code: Optional[str]=None
    discount_amount: Optional[float]=None
    shipping_address: str
    payment_method: Optional[str]=None
    status: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ProductImages(BaseModel):
    product_id: int
    image_url: str
    sort_order: Optional[Union[int, float]]=None
    is_primary: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadProductImages(BaseModel):
    product_id: int
    image_url: str
    sort_order: Optional[Union[int, float]]=None
    is_primary: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ProductIngredients(BaseModel):
    product_id: int
    ingredient_name: str
    is_key_ingredient: Optional[Union[int, float]]=None
    sort_order: Optional[Union[int, float]]=None


class ReadProductIngredients(BaseModel):
    product_id: int
    ingredient_name: str
    is_key_ingredient: Optional[Union[int, float]]=None
    sort_order: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class ProductSkinTypes(BaseModel):
    product_id: int
    skin_type: str


class ReadProductSkinTypes(BaseModel):
    product_id: int
    skin_type: str
    class Config:
        from_attributes = True


class ProductTags(BaseModel):
    product_id: int
    tag: str


class ReadProductTags(BaseModel):
    product_id: int
    tag: str
    class Config:
        from_attributes = True


class Products(BaseModel):
    name: str
    brand: str
    category: str
    description: Optional[str]=None
    price: float
    sale_price: Optional[float]=None
    stock_quantity: int
    average_rating: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProducts(BaseModel):
    name: str
    brand: str
    category: str
    description: Optional[str]=None
    price: float
    sale_price: Optional[float]=None
    stock_quantity: int
    average_rating: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    name: str
    skin_type: Optional[str]=None
    skin_concerns: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    name: str
    skin_type: Optional[str]=None
    skin_concerns: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Promotions(BaseModel):
    title: str
    description: Optional[str]=None
    banner_image_url: Optional[str]=None
    starts_at_dt: Any
    ends_at_dt: Any
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadPromotions(BaseModel):
    title: str
    description: Optional[str]=None
    banner_image_url: Optional[str]=None
    starts_at_dt: Any
    ends_at_dt: Any
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ReviewPhotos(BaseModel):
    review_id: int
    photo_url: str
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadReviewPhotos(BaseModel):
    review_id: int
    photo_url: str
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Reviews(BaseModel):
    product_id: int
    user_id: int
    rating: int
    comment: Optional[str]=None
    verified_purchase: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadReviews(BaseModel):
    product_id: int
    user_id: int
    rating: int
    comment: Optional[str]=None
    verified_purchase: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserAddresses(BaseModel):
    user_id: int
    label: Optional[str]=None
    full_name: str
    address_line1: str
    address_line2: Optional[str]=None
    city: str
    state: Optional[str]=None
    postal_code: str
    country: str
    is_default: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadUserAddresses(BaseModel):
    user_id: int
    label: Optional[str]=None
    full_name: str
    address_line1: str
    address_line2: Optional[str]=None
    city: str
    state: Optional[str]=None
    postal_code: str
    country: str
    is_default: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class WishlistNotifications(BaseModel):
    user_id: int
    product_id: int
    notification_type: str
    is_sent: Optional[Union[int, float]]=None
    sent_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadWishlistNotifications(BaseModel):
    user_id: int
    product_id: int
    notification_type: str
    is_sent: Optional[Union[int, float]]=None
    sent_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Wishlists(BaseModel):
    user_id: int
    product_id: int
    created_at_dt: Optional[Any]=None


class ReadWishlists(BaseModel):
    user_id: int
    product_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostCuratedCollections(BaseModel):
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    slug: str = Field(..., max_length=255)
    cover_image_url: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCuratedCollectionsId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    slug: str = Field(..., max_length=255)
    cover_image_url: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProducts(BaseModel):
    name: str = Field(..., max_length=255)
    brand: str = Field(..., max_length=100)
    category: str = Field(..., max_length=100)
    description: Optional[str]=None
    price: Any = Field(...)
    sale_price: Optional[Any]=None
    stock_quantity: Union[int, float] = Field(...)
    average_rating: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserAddresses(BaseModel):
    user_id: Union[int, float] = Field(...)
    label: Optional[str]=None
    full_name: str = Field(..., max_length=255)
    address_line1: str = Field(..., max_length=255)
    address_line2: Optional[str]=None
    city: str = Field(..., max_length=100)
    state: Optional[str]=None
    postal_code: str = Field(..., max_length=20)
    country: str = Field(..., max_length=100)
    is_default: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    brand: str = Field(..., max_length=100)
    category: str = Field(..., max_length=100)
    description: Optional[str]=None
    price: Any = Field(...)
    sale_price: Optional[Any]=None
    stock_quantity: Union[int, float] = Field(...)
    average_rating: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOrders(BaseModel):
    user_id: Optional[Union[int, float]]=None
    guest_email: Optional[str]=None
    total_amount: Any = Field(...)
    discount_code: Optional[str]=None
    discount_amount: Optional[Any]=None
    shipping_address: str = Field(..., max_length=100)
    payment_method: Optional[str]=None
    status: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOrdersId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    guest_email: Optional[str]=None
    total_amount: Any = Field(...)
    discount_code: Optional[str]=None
    discount_amount: Optional[Any]=None
    shipping_address: str = Field(..., max_length=100)
    payment_method: Optional[str]=None
    status: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProductIngredients(BaseModel):
    product_id: Union[int, float] = Field(...)
    ingredient_name: str = Field(..., max_length=255)
    is_key_ingredient: Optional[Union[int, float]]=None
    sort_order: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PostDiscountCodes(BaseModel):
    code: str = Field(..., max_length=100)
    description: Optional[str]=None
    discount_type: str = Field(..., max_length=20)
    discount_value: Any = Field(...)
    min_order_amount: Optional[Any]=None
    max_uses: Optional[Union[int, float]]=None
    times_used: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    expires_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserAddressesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    label: Optional[str]=None
    full_name: str = Field(..., max_length=255)
    address_line1: str = Field(..., max_length=255)
    address_line2: Optional[str]=None
    city: str = Field(..., max_length=100)
    state: Optional[str]=None
    postal_code: str = Field(..., max_length=20)
    country: str = Field(..., max_length=100)
    is_default: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDiscountCodesId(BaseModel):
    id: str = Field(..., max_length=100)
    code: str = Field(..., max_length=100)
    description: Optional[str]=None
    discount_type: str = Field(..., max_length=20)
    discount_value: Any = Field(...)
    min_order_amount: Optional[Any]=None
    max_uses: Optional[Union[int, float]]=None
    times_used: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    expires_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCollectionProducts(BaseModel):
    collection_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    sort_order: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutCollectionProductsId(BaseModel):
    id: str = Field(..., max_length=100)
    collection_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    sort_order: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutProductIngredientsId(BaseModel):
    id: str = Field(..., max_length=100)
    product_id: Union[int, float] = Field(...)
    ingredient_name: str = Field(..., max_length=255)
    is_key_ingredient: Optional[Union[int, float]]=None
    sort_order: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWishlistNotifications(BaseModel):
    user_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=50)
    is_sent: Optional[Union[int, float]]=None
    sent_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWishlistNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=50)
    is_sent: Optional[Union[int, float]]=None
    sent_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    skin_type: Optional[str]=None
    skin_concerns: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOrderItems(BaseModel):
    order_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    quantity: Union[int, float] = Field(...)
    unit_price: Any = Field(...)

    class Config:
        from_attributes = True



class PutOrderItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    order_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    quantity: Union[int, float] = Field(...)
    unit_price: Any = Field(...)

    class Config:
        from_attributes = True



class PostBrands(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    logo_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBrandsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    logo_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProductSkinTypes(BaseModel):
    product_id: Union[int, float] = Field(...)
    skin_type: str = Field(..., max_length=50)

    class Config:
        from_attributes = True



class PutProductSkinTypesId(BaseModel):
    id: str = Field(..., max_length=100)
    product_id: Union[int, float] = Field(...)
    skin_type: str = Field(..., max_length=50)

    class Config:
        from_attributes = True



class PostReviewPhotos(BaseModel):
    review_id: Union[int, float] = Field(...)
    photo_url: str = Field(..., max_length=500)
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPromotions(BaseModel):
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    banner_image_url: Optional[str]=None
    starts_at_dt: str = Field(..., max_length=100)
    ends_at_dt: str = Field(..., max_length=100)
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPromotionsId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    banner_image_url: Optional[str]=None
    starts_at_dt: str = Field(..., max_length=100)
    ends_at_dt: str = Field(..., max_length=100)
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProductTags(BaseModel):
    product_id: Union[int, float] = Field(...)
    tag: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostReviews(BaseModel):
    product_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    rating: Union[int, float] = Field(...)
    comment: Optional[str]=None
    verified_purchase: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReviewsId(BaseModel):
    id: str = Field(..., max_length=100)
    product_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    rating: Union[int, float] = Field(...)
    comment: Optional[str]=None
    verified_purchase: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCategories(BaseModel):
    name: str = Field(..., max_length=100)
    parent_category_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    parent_category_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCartItems(BaseModel):
    user_id: Optional[Union[int, float]]=None
    session_id: Optional[str]=None
    product_id: Union[int, float] = Field(...)
    quantity: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCartItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    session_id: Optional[str]=None
    product_id: Union[int, float] = Field(...)
    quantity: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReviewPhotosId(BaseModel):
    id: str = Field(..., max_length=100)
    review_id: Union[int, float] = Field(...)
    photo_url: str = Field(..., max_length=500)
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    skin_type: Optional[str]=None
    skin_concerns: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductTagsId(BaseModel):
    id: str = Field(..., max_length=100)
    product_id: Union[int, float] = Field(...)
    tag: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostProductImages(BaseModel):
    product_id: Union[int, float] = Field(...)
    image_url: str = Field(..., max_length=500)
    sort_order: Optional[Union[int, float]]=None
    is_primary: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductImagesId(BaseModel):
    id: str = Field(..., max_length=100)
    product_id: Union[int, float] = Field(...)
    image_url: str = Field(..., max_length=500)
    sort_order: Optional[Union[int, float]]=None
    is_primary: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWishlists(BaseModel):
    user_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWishlistsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    product_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetCuratedCollectionsIdQueryParams(BaseModel):
    """Query parameter validation for get_curated_collections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCuratedCollectionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_curated_collections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductsIdQueryParams(BaseModel):
    """Query parameter validation for get_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductsIdQueryParams(BaseModel):
    """Query parameter validation for delete_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOrdersIdQueryParams(BaseModel):
    """Query parameter validation for get_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOrdersIdQueryParams(BaseModel):
    """Query parameter validation for delete_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserAddressesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_addresses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDiscountCodesIdQueryParams(BaseModel):
    """Query parameter validation for get_discount_codes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductIngredientsIdQueryParams(BaseModel):
    """Query parameter validation for get_product_ingredients_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserAddressesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_addresses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDiscountCodesIdQueryParams(BaseModel):
    """Query parameter validation for delete_discount_codes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCollectionProductsIdQueryParams(BaseModel):
    """Query parameter validation for get_collection_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCollectionProductsIdQueryParams(BaseModel):
    """Query parameter validation for delete_collection_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductIngredientsIdQueryParams(BaseModel):
    """Query parameter validation for delete_product_ingredients_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWishlistNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_wishlist_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductSkinTypesIdQueryParams(BaseModel):
    """Query parameter validation for get_product_skin_types_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPromotionsIdQueryParams(BaseModel):
    """Query parameter validation for get_promotions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCartItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_cart_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_order_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_order_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBrandsIdQueryParams(BaseModel):
    """Query parameter validation for get_brands_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBrandsIdQueryParams(BaseModel):
    """Query parameter validation for delete_brands_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReviewPhotosIdQueryParams(BaseModel):
    """Query parameter validation for get_review_photos_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_product_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReviewsIdQueryParams(BaseModel):
    """Query parameter validation for get_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReviewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCartItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_cart_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductSkinTypesIdQueryParams(BaseModel):
    """Query parameter validation for delete_product_skin_types_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReviewPhotosIdQueryParams(BaseModel):
    """Query parameter validation for delete_review_photos_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWishlistsIdQueryParams(BaseModel):
    """Query parameter validation for get_wishlists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWishlistNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_wishlist_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePromotionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_promotions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_product_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductImagesIdQueryParams(BaseModel):
    """Query parameter validation for get_product_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductImagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_product_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWishlistsIdQueryParams(BaseModel):
    """Query parameter validation for delete_wishlists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
