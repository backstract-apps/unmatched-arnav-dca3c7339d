from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_curated_collections(
    request: Request,
    db: Session,
):

    query = db.query(models.CuratedCollections)

    curated_collections_all = query.all()
    curated_collections_all = (
        [new_data.to_dict() for new_data in curated_collections_all]
        if curated_collections_all
        else curated_collections_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"curated_collections_all": curated_collections_all},
    }
    return res


async def get_curated_collections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CuratedCollections)
    query = query.filter(and_(models.CuratedCollections.id == id))

    curated_collections_one = query.first()

    curated_collections_one = (
        (
            curated_collections_one.to_dict()
            if hasattr(curated_collections_one, "to_dict")
            else vars(curated_collections_one)
        )
        if curated_collections_one
        else curated_collections_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"curated_collections_one": curated_collections_one},
    }
    return res


async def post_curated_collections(
    request: Request,
    db: Session,
    raw_data: schemas.PostCuratedCollections,
):
    title: str = raw_data.title
    description: str = raw_data.description
    slug: str = raw_data.slug
    cover_image_url: str = raw_data.cover_image_url
    is_active: Union[int, float] = raw_data.is_active
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "slug": slug,
        "title": title,
        "is_active": is_active,
        "sort_order": sort_order,
        "description": description,
        "created_at_dt": created_at_dt,
        "cover_image_url": cover_image_url,
    }
    new_curated_collections = models.CuratedCollections(**record_to_be_added)
    db.add(new_curated_collections)
    db.commit()
    db.refresh(new_curated_collections)
    curated_collections_inserted_record = new_curated_collections.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "curated_collections_inserted_record": curated_collections_inserted_record
        },
    }
    return res


async def put_curated_collections_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCuratedCollectionsId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    description: str = raw_data.description
    slug: str = raw_data.slug
    cover_image_url: str = raw_data.cover_image_url
    is_active: Union[int, float] = raw_data.is_active
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CuratedCollections)
    query = query.filter(and_(models.CuratedCollections.id == id))
    curated_collections_edited_record = query.first()

    if curated_collections_edited_record:
        for key, value in {
            "id": id,
            "slug": slug,
            "title": title,
            "is_active": is_active,
            "sort_order": sort_order,
            "description": description,
            "created_at_dt": created_at_dt,
            "cover_image_url": cover_image_url,
        }.items():
            setattr(curated_collections_edited_record, key, value)

        db.commit()

        db.refresh(curated_collections_edited_record)

        curated_collections_edited_record = (
            curated_collections_edited_record.to_dict()
            if hasattr(curated_collections_edited_record, "to_dict")
            else vars(curated_collections_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "curated_collections_edited_record": curated_collections_edited_record
        },
    }
    return res


async def get_discount_codes(
    request: Request,
    db: Session,
):

    query = db.query(models.DiscountCodes)

    discount_codes_all = query.all()
    discount_codes_all = (
        [new_data.to_dict() for new_data in discount_codes_all]
        if discount_codes_all
        else discount_codes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"discount_codes_all": discount_codes_all},
    }
    return res


async def delete_curated_collections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CuratedCollections)
    query = query.filter(and_(models.CuratedCollections.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        curated_collections_deleted = record_to_delete.to_dict()
    else:
        curated_collections_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"curated_collections_deleted": curated_collections_deleted},
    }
    return res


async def get_products(
    request: Request,
    db: Session,
):

    query = db.query(models.Products)

    products_all = query.all()
    products_all = (
        [new_data.to_dict() for new_data in products_all]
        if products_all
        else products_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_all": products_all},
    }
    return res


async def get_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))

    products_one = query.first()

    products_one = (
        (
            products_one.to_dict()
            if hasattr(products_one, "to_dict")
            else vars(products_one)
        )
        if products_one
        else products_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_one": products_one},
    }
    return res


async def post_products(
    request: Request,
    db: Session,
    raw_data: schemas.PostProducts,
):
    name: str = raw_data.name
    brand: str = raw_data.brand
    category: str = raw_data.category
    description: str = raw_data.description
    price: float = raw_data.price
    sale_price: float = raw_data.sale_price
    stock_quantity: Union[int, float] = raw_data.stock_quantity
    average_rating: float = raw_data.average_rating
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "brand": brand,
        "price": price,
        "category": category,
        "sale_price": sale_price,
        "description": description,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "average_rating": average_rating,
        "stock_quantity": stock_quantity,
    }
    new_products = models.Products(**record_to_be_added)
    db.add(new_products)
    db.commit()
    db.refresh(new_products)
    products_inserted_record = new_products.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_inserted_record": products_inserted_record},
    }
    return res


async def post_user_addresses(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserAddresses,
):
    user_id: Union[int, float] = raw_data.user_id
    label: str = raw_data.label
    full_name: str = raw_data.full_name
    address_line1: str = raw_data.address_line1
    address_line2: str = raw_data.address_line2
    city: str = raw_data.city
    state: str = raw_data.state
    postal_code: str = raw_data.postal_code
    country: str = raw_data.country
    is_default: Union[int, float] = raw_data.is_default
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "city": city,
        "label": label,
        "state": state,
        "country": country,
        "user_id": user_id,
        "full_name": full_name,
        "is_default": is_default,
        "postal_code": postal_code,
        "address_line1": address_line1,
        "address_line2": address_line2,
        "created_at_dt": created_at_dt,
    }
    new_user_addresses = models.UserAddresses(**record_to_be_added)
    db.add(new_user_addresses)
    db.commit()
    db.refresh(new_user_addresses)
    user_addresses_inserted_record = new_user_addresses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_addresses_inserted_record": user_addresses_inserted_record},
    }
    return res


async def put_products_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    brand: str = raw_data.brand
    category: str = raw_data.category
    description: str = raw_data.description
    price: float = raw_data.price
    sale_price: float = raw_data.sale_price
    stock_quantity: Union[int, float] = raw_data.stock_quantity
    average_rating: float = raw_data.average_rating
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))
    products_edited_record = query.first()

    if products_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "brand": brand,
            "price": price,
            "category": category,
            "sale_price": sale_price,
            "description": description,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "average_rating": average_rating,
            "stock_quantity": stock_quantity,
        }.items():
            setattr(products_edited_record, key, value)

        db.commit()

        db.refresh(products_edited_record)

        products_edited_record = (
            products_edited_record.to_dict()
            if hasattr(products_edited_record, "to_dict")
            else vars(products_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_edited_record": products_edited_record},
    }
    return res


async def delete_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        products_deleted = record_to_delete.to_dict()
    else:
        products_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_deleted": products_deleted},
    }
    return res


async def get_orders(
    request: Request,
    db: Session,
):

    query = db.query(models.Orders)

    orders_all = query.all()
    orders_all = (
        [new_data.to_dict() for new_data in orders_all] if orders_all else orders_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_all": orders_all},
    }
    return res


async def get_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Orders)
    query = query.filter(and_(models.Orders.id == id))

    orders_one = query.first()

    orders_one = (
        (orders_one.to_dict() if hasattr(orders_one, "to_dict") else vars(orders_one))
        if orders_one
        else orders_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_one": orders_one},
    }
    return res


async def post_orders(
    request: Request,
    db: Session,
    raw_data: schemas.PostOrders,
):
    user_id: Union[int, float] = raw_data.user_id
    guest_email: str = raw_data.guest_email
    total_amount: float = raw_data.total_amount
    discount_code: str = raw_data.discount_code
    discount_amount: float = raw_data.discount_amount
    shipping_address: str = raw_data.shipping_address
    payment_method: str = raw_data.payment_method
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "guest_email": guest_email,
        "total_amount": total_amount,
        "created_at_dt": created_at_dt,
        "discount_code": discount_code,
        "updated_at_dt": updated_at_dt,
        "payment_method": payment_method,
        "discount_amount": discount_amount,
        "shipping_address": shipping_address,
    }
    new_orders = models.Orders(**record_to_be_added)
    db.add(new_orders)
    db.commit()
    db.refresh(new_orders)
    orders_inserted_record = new_orders.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_inserted_record": orders_inserted_record},
    }
    return res


async def put_orders_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOrdersId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    guest_email: str = raw_data.guest_email
    total_amount: float = raw_data.total_amount
    discount_code: str = raw_data.discount_code
    discount_amount: float = raw_data.discount_amount
    shipping_address: str = raw_data.shipping_address
    payment_method: str = raw_data.payment_method
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Orders)
    query = query.filter(and_(models.Orders.id == id))
    orders_edited_record = query.first()

    if orders_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "guest_email": guest_email,
            "total_amount": total_amount,
            "created_at_dt": created_at_dt,
            "discount_code": discount_code,
            "updated_at_dt": updated_at_dt,
            "payment_method": payment_method,
            "discount_amount": discount_amount,
            "shipping_address": shipping_address,
        }.items():
            setattr(orders_edited_record, key, value)

        db.commit()

        db.refresh(orders_edited_record)

        orders_edited_record = (
            orders_edited_record.to_dict()
            if hasattr(orders_edited_record, "to_dict")
            else vars(orders_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_edited_record": orders_edited_record},
    }
    return res


async def delete_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Orders)
    query = query.filter(and_(models.Orders.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        orders_deleted = record_to_delete.to_dict()
    else:
        orders_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_deleted": orders_deleted},
    }
    return res


async def get_user_addresses(
    request: Request,
    db: Session,
):

    query = db.query(models.UserAddresses)

    user_addresses_all = query.all()
    user_addresses_all = (
        [new_data.to_dict() for new_data in user_addresses_all]
        if user_addresses_all
        else user_addresses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_addresses_all": user_addresses_all},
    }
    return res


async def get_user_addresses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserAddresses)
    query = query.filter(and_(models.UserAddresses.id == id))

    user_addresses_one = query.first()

    user_addresses_one = (
        (
            user_addresses_one.to_dict()
            if hasattr(user_addresses_one, "to_dict")
            else vars(user_addresses_one)
        )
        if user_addresses_one
        else user_addresses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_addresses_one": user_addresses_one},
    }
    return res


async def post_product_ingredients(
    request: Request,
    db: Session,
    raw_data: schemas.PostProductIngredients,
):
    product_id: Union[int, float] = raw_data.product_id
    ingredient_name: str = raw_data.ingredient_name
    is_key_ingredient: Union[int, float] = raw_data.is_key_ingredient
    sort_order: Union[int, float] = raw_data.sort_order

    record_to_be_added = {
        "product_id": product_id,
        "sort_order": sort_order,
        "ingredient_name": ingredient_name,
        "is_key_ingredient": is_key_ingredient,
    }
    new_product_ingredients = models.ProductIngredients(**record_to_be_added)
    db.add(new_product_ingredients)
    db.commit()
    db.refresh(new_product_ingredients)
    product_ingredients_inserted_record = new_product_ingredients.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "product_ingredients_inserted_record": product_ingredients_inserted_record
        },
    }
    return res


async def get_discount_codes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DiscountCodes)
    query = query.filter(and_(models.DiscountCodes.id == id))

    discount_codes_one = query.first()

    discount_codes_one = (
        (
            discount_codes_one.to_dict()
            if hasattr(discount_codes_one, "to_dict")
            else vars(discount_codes_one)
        )
        if discount_codes_one
        else discount_codes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"discount_codes_one": discount_codes_one},
    }
    return res


async def get_product_ingredients(
    request: Request,
    db: Session,
):

    query = db.query(models.ProductIngredients)

    product_ingredients_all = query.all()
    product_ingredients_all = (
        [new_data.to_dict() for new_data in product_ingredients_all]
        if product_ingredients_all
        else product_ingredients_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_ingredients_all": product_ingredients_all},
    }
    return res


async def get_collection_products(
    request: Request,
    db: Session,
):

    query = db.query(models.CollectionProducts)

    collection_products_all = query.all()
    collection_products_all = (
        [new_data.to_dict() for new_data in collection_products_all]
        if collection_products_all
        else collection_products_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collection_products_all": collection_products_all},
    }
    return res


async def post_discount_codes(
    request: Request,
    db: Session,
    raw_data: schemas.PostDiscountCodes,
):
    code: str = raw_data.code
    description: str = raw_data.description
    discount_type: str = raw_data.discount_type
    discount_value: float = raw_data.discount_value
    min_order_amount: float = raw_data.min_order_amount
    max_uses: Union[int, float] = raw_data.max_uses
    times_used: Union[int, float] = raw_data.times_used
    is_active: Union[int, float] = raw_data.is_active
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "code": code,
        "max_uses": max_uses,
        "is_active": is_active,
        "times_used": times_used,
        "description": description,
        "created_at_dt": created_at_dt,
        "discount_type": discount_type,
        "expires_at_dt": expires_at_dt,
        "discount_value": discount_value,
        "min_order_amount": min_order_amount,
    }
    new_discount_codes = models.DiscountCodes(**record_to_be_added)
    db.add(new_discount_codes)
    db.commit()
    db.refresh(new_discount_codes)
    discount_codes_inserted_record = new_discount_codes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"discount_codes_inserted_record": discount_codes_inserted_record},
    }
    return res


async def get_product_ingredients_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductIngredients)
    query = query.filter(and_(models.ProductIngredients.id == id))

    product_ingredients_one = query.first()

    product_ingredients_one = (
        (
            product_ingredients_one.to_dict()
            if hasattr(product_ingredients_one, "to_dict")
            else vars(product_ingredients_one)
        )
        if product_ingredients_one
        else product_ingredients_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_ingredients_one": product_ingredients_one},
    }
    return res


async def put_user_addresses_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserAddressesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    label: str = raw_data.label
    full_name: str = raw_data.full_name
    address_line1: str = raw_data.address_line1
    address_line2: str = raw_data.address_line2
    city: str = raw_data.city
    state: str = raw_data.state
    postal_code: str = raw_data.postal_code
    country: str = raw_data.country
    is_default: Union[int, float] = raw_data.is_default
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserAddresses)
    query = query.filter(and_(models.UserAddresses.id == id))
    user_addresses_edited_record = query.first()

    if user_addresses_edited_record:
        for key, value in {
            "id": id,
            "city": city,
            "label": label,
            "state": state,
            "country": country,
            "user_id": user_id,
            "full_name": full_name,
            "is_default": is_default,
            "postal_code": postal_code,
            "address_line1": address_line1,
            "address_line2": address_line2,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(user_addresses_edited_record, key, value)

        db.commit()

        db.refresh(user_addresses_edited_record)

        user_addresses_edited_record = (
            user_addresses_edited_record.to_dict()
            if hasattr(user_addresses_edited_record, "to_dict")
            else vars(user_addresses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_addresses_edited_record": user_addresses_edited_record},
    }
    return res


async def delete_user_addresses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserAddresses)
    query = query.filter(and_(models.UserAddresses.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_addresses_deleted = record_to_delete.to_dict()
    else:
        user_addresses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_addresses_deleted": user_addresses_deleted},
    }
    return res


async def put_discount_codes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDiscountCodesId,
):
    id: str = raw_data.id
    code: str = raw_data.code
    description: str = raw_data.description
    discount_type: str = raw_data.discount_type
    discount_value: float = raw_data.discount_value
    min_order_amount: float = raw_data.min_order_amount
    max_uses: Union[int, float] = raw_data.max_uses
    times_used: Union[int, float] = raw_data.times_used
    is_active: Union[int, float] = raw_data.is_active
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DiscountCodes)
    query = query.filter(and_(models.DiscountCodes.id == id))
    discount_codes_edited_record = query.first()

    if discount_codes_edited_record:
        for key, value in {
            "id": id,
            "code": code,
            "max_uses": max_uses,
            "is_active": is_active,
            "times_used": times_used,
            "description": description,
            "created_at_dt": created_at_dt,
            "discount_type": discount_type,
            "expires_at_dt": expires_at_dt,
            "discount_value": discount_value,
            "min_order_amount": min_order_amount,
        }.items():
            setattr(discount_codes_edited_record, key, value)

        db.commit()

        db.refresh(discount_codes_edited_record)

        discount_codes_edited_record = (
            discount_codes_edited_record.to_dict()
            if hasattr(discount_codes_edited_record, "to_dict")
            else vars(discount_codes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"discount_codes_edited_record": discount_codes_edited_record},
    }
    return res


async def delete_discount_codes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DiscountCodes)
    query = query.filter(and_(models.DiscountCodes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        discount_codes_deleted = record_to_delete.to_dict()
    else:
        discount_codes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"discount_codes_deleted": discount_codes_deleted},
    }
    return res


async def get_collection_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CollectionProducts)
    query = query.filter(and_(models.CollectionProducts.id == id))

    collection_products_one = query.first()

    collection_products_one = (
        (
            collection_products_one.to_dict()
            if hasattr(collection_products_one, "to_dict")
            else vars(collection_products_one)
        )
        if collection_products_one
        else collection_products_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collection_products_one": collection_products_one},
    }
    return res


async def post_collection_products(
    request: Request,
    db: Session,
    raw_data: schemas.PostCollectionProducts,
):
    collection_id: Union[int, float] = raw_data.collection_id
    product_id: Union[int, float] = raw_data.product_id
    sort_order: Union[int, float] = raw_data.sort_order

    record_to_be_added = {
        "product_id": product_id,
        "sort_order": sort_order,
        "collection_id": collection_id,
    }
    new_collection_products = models.CollectionProducts(**record_to_be_added)
    db.add(new_collection_products)
    db.commit()
    db.refresh(new_collection_products)
    collection_products_inserted_record = new_collection_products.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "collection_products_inserted_record": collection_products_inserted_record
        },
    }
    return res


async def put_collection_products_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCollectionProductsId,
):
    id: str = raw_data.id
    collection_id: Union[int, float] = raw_data.collection_id
    product_id: Union[int, float] = raw_data.product_id
    sort_order: Union[int, float] = raw_data.sort_order

    query = db.query(models.CollectionProducts)
    query = query.filter(and_(models.CollectionProducts.id == id))
    collection_products_edited_record = query.first()

    if collection_products_edited_record:
        for key, value in {
            "id": id,
            "product_id": product_id,
            "sort_order": sort_order,
            "collection_id": collection_id,
        }.items():
            setattr(collection_products_edited_record, key, value)

        db.commit()

        db.refresh(collection_products_edited_record)

        collection_products_edited_record = (
            collection_products_edited_record.to_dict()
            if hasattr(collection_products_edited_record, "to_dict")
            else vars(collection_products_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "collection_products_edited_record": collection_products_edited_record
        },
    }
    return res


async def delete_collection_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CollectionProducts)
    query = query.filter(and_(models.CollectionProducts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        collection_products_deleted = record_to_delete.to_dict()
    else:
        collection_products_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collection_products_deleted": collection_products_deleted},
    }
    return res


async def put_product_ingredients_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductIngredientsId,
):
    id: str = raw_data.id
    product_id: Union[int, float] = raw_data.product_id
    ingredient_name: str = raw_data.ingredient_name
    is_key_ingredient: Union[int, float] = raw_data.is_key_ingredient
    sort_order: Union[int, float] = raw_data.sort_order

    query = db.query(models.ProductIngredients)
    query = query.filter(and_(models.ProductIngredients.id == id))
    product_ingredients_edited_record = query.first()

    if product_ingredients_edited_record:
        for key, value in {
            "id": id,
            "product_id": product_id,
            "sort_order": sort_order,
            "ingredient_name": ingredient_name,
            "is_key_ingredient": is_key_ingredient,
        }.items():
            setattr(product_ingredients_edited_record, key, value)

        db.commit()

        db.refresh(product_ingredients_edited_record)

        product_ingredients_edited_record = (
            product_ingredients_edited_record.to_dict()
            if hasattr(product_ingredients_edited_record, "to_dict")
            else vars(product_ingredients_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "product_ingredients_edited_record": product_ingredients_edited_record
        },
    }
    return res


async def delete_product_ingredients_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductIngredients)
    query = query.filter(and_(models.ProductIngredients.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        product_ingredients_deleted = record_to_delete.to_dict()
    else:
        product_ingredients_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_ingredients_deleted": product_ingredients_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def get_wishlist_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WishlistNotifications)
    query = query.filter(and_(models.WishlistNotifications.id == id))

    wishlist_notifications_one = query.first()

    wishlist_notifications_one = (
        (
            wishlist_notifications_one.to_dict()
            if hasattr(wishlist_notifications_one, "to_dict")
            else vars(wishlist_notifications_one)
        )
        if wishlist_notifications_one
        else wishlist_notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlist_notifications_one": wishlist_notifications_one},
    }
    return res


async def get_wishlist_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.WishlistNotifications)

    wishlist_notifications_all = query.all()
    wishlist_notifications_all = (
        [new_data.to_dict() for new_data in wishlist_notifications_all]
        if wishlist_notifications_all
        else wishlist_notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlist_notifications_all": wishlist_notifications_all},
    }
    return res


async def get_order_items(
    request: Request,
    db: Session,
):

    query = db.query(models.OrderItems)

    order_items_all = query.all()
    order_items_all = (
        [new_data.to_dict() for new_data in order_items_all]
        if order_items_all
        else order_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_all": order_items_all},
    }
    return res


async def get_product_skin_types(
    request: Request,
    db: Session,
):

    query = db.query(models.ProductSkinTypes)

    product_skin_types_all = query.all()
    product_skin_types_all = (
        [new_data.to_dict() for new_data in product_skin_types_all]
        if product_skin_types_all
        else product_skin_types_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_skin_types_all": product_skin_types_all},
    }
    return res


async def get_product_skin_types_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductSkinTypes)
    query = query.filter(and_(models.ProductSkinTypes.id == id))

    product_skin_types_one = query.first()

    product_skin_types_one = (
        (
            product_skin_types_one.to_dict()
            if hasattr(product_skin_types_one, "to_dict")
            else vars(product_skin_types_one)
        )
        if product_skin_types_one
        else product_skin_types_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_skin_types_one": product_skin_types_one},
    }
    return res


async def get_brands(
    request: Request,
    db: Session,
):

    query = db.query(models.Brands)

    brands_all = query.all()
    brands_all = (
        [new_data.to_dict() for new_data in brands_all] if brands_all else brands_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brands_all": brands_all},
    }
    return res


async def get_reviews(
    request: Request,
    db: Session,
):

    query = db.query(models.Reviews)

    reviews_all = query.all()
    reviews_all = (
        [new_data.to_dict() for new_data in reviews_all] if reviews_all else reviews_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_all": reviews_all},
    }
    return res


async def get_promotions(
    request: Request,
    db: Session,
):

    query = db.query(models.Promotions)

    promotions_all = query.all()
    promotions_all = (
        [new_data.to_dict() for new_data in promotions_all]
        if promotions_all
        else promotions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promotions_all": promotions_all},
    }
    return res


async def get_cart_items(
    request: Request,
    db: Session,
):

    query = db.query(models.CartItems)

    cart_items_all = query.all()
    cart_items_all = (
        [new_data.to_dict() for new_data in cart_items_all]
        if cart_items_all
        else cart_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cart_items_all": cart_items_all},
    }
    return res


async def get_promotions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Promotions)
    query = query.filter(and_(models.Promotions.id == id))

    promotions_one = query.first()

    promotions_one = (
        (
            promotions_one.to_dict()
            if hasattr(promotions_one, "to_dict")
            else vars(promotions_one)
        )
        if promotions_one
        else promotions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promotions_one": promotions_one},
    }
    return res


async def get_cart_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CartItems)
    query = query.filter(and_(models.CartItems.id == id))

    cart_items_one = query.first()

    cart_items_one = (
        (
            cart_items_one.to_dict()
            if hasattr(cart_items_one, "to_dict")
            else vars(cart_items_one)
        )
        if cart_items_one
        else cart_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cart_items_one": cart_items_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def get_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.Categories)

    categories_all = query.all()
    categories_all = (
        [new_data.to_dict() for new_data in categories_all]
        if categories_all
        else categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_all": categories_all},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def get_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    categories_one = query.first()

    categories_one = (
        (
            categories_one.to_dict()
            if hasattr(categories_one, "to_dict")
            else vars(categories_one)
        )
        if categories_one
        else categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_one": categories_one},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_wishlist_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostWishlistNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    notification_type: str = raw_data.notification_type
    is_sent: Union[int, float] = raw_data.is_sent
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_sent": is_sent,
        "user_id": user_id,
        "product_id": product_id,
        "sent_at_dt": sent_at_dt,
        "created_at_dt": created_at_dt,
        "notification_type": notification_type,
    }
    new_wishlist_notifications = models.WishlistNotifications(**record_to_be_added)
    db.add(new_wishlist_notifications)
    db.commit()
    db.refresh(new_wishlist_notifications)
    wishlist_notifications_inserted_record = new_wishlist_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "wishlist_notifications_inserted_record": wishlist_notifications_inserted_record
        },
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def put_wishlist_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWishlistNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    notification_type: str = raw_data.notification_type
    is_sent: Union[int, float] = raw_data.is_sent
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.WishlistNotifications)
    query = query.filter(and_(models.WishlistNotifications.id == id))
    wishlist_notifications_edited_record = query.first()

    if wishlist_notifications_edited_record:
        for key, value in {
            "id": id,
            "is_sent": is_sent,
            "user_id": user_id,
            "product_id": product_id,
            "sent_at_dt": sent_at_dt,
            "created_at_dt": created_at_dt,
            "notification_type": notification_type,
        }.items():
            setattr(wishlist_notifications_edited_record, key, value)

        db.commit()

        db.refresh(wishlist_notifications_edited_record)

        wishlist_notifications_edited_record = (
            wishlist_notifications_edited_record.to_dict()
            if hasattr(wishlist_notifications_edited_record, "to_dict")
            else vars(wishlist_notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "wishlist_notifications_edited_record": wishlist_notifications_edited_record
        },
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    skin_type: str = raw_data.skin_type
    skin_concerns: str = raw_data.skin_concerns
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "skin_type": skin_type,
        "created_at_dt": created_at_dt,
        "skin_concerns": skin_concerns,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def get_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OrderItems)
    query = query.filter(and_(models.OrderItems.id == id))

    order_items_one = query.first()

    order_items_one = (
        (
            order_items_one.to_dict()
            if hasattr(order_items_one, "to_dict")
            else vars(order_items_one)
        )
        if order_items_one
        else order_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_one": order_items_one},
    }
    return res


async def post_order_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostOrderItems,
):
    order_id: Union[int, float] = raw_data.order_id
    product_id: Union[int, float] = raw_data.product_id
    quantity: Union[int, float] = raw_data.quantity
    unit_price: float = raw_data.unit_price

    record_to_be_added = {
        "order_id": order_id,
        "quantity": quantity,
        "product_id": product_id,
        "unit_price": unit_price,
    }
    new_order_items = models.OrderItems(**record_to_be_added)
    db.add(new_order_items)
    db.commit()
    db.refresh(new_order_items)
    order_items_inserted_record = new_order_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_inserted_record": order_items_inserted_record},
    }
    return res


async def put_order_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOrderItemsId,
):
    id: str = raw_data.id
    order_id: Union[int, float] = raw_data.order_id
    product_id: Union[int, float] = raw_data.product_id
    quantity: Union[int, float] = raw_data.quantity
    unit_price: float = raw_data.unit_price

    query = db.query(models.OrderItems)
    query = query.filter(and_(models.OrderItems.id == id))
    order_items_edited_record = query.first()

    if order_items_edited_record:
        for key, value in {
            "id": id,
            "order_id": order_id,
            "quantity": quantity,
            "product_id": product_id,
            "unit_price": unit_price,
        }.items():
            setattr(order_items_edited_record, key, value)

        db.commit()

        db.refresh(order_items_edited_record)

        order_items_edited_record = (
            order_items_edited_record.to_dict()
            if hasattr(order_items_edited_record, "to_dict")
            else vars(order_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_edited_record": order_items_edited_record},
    }
    return res


async def delete_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OrderItems)
    query = query.filter(and_(models.OrderItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        order_items_deleted = record_to_delete.to_dict()
    else:
        order_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_deleted": order_items_deleted},
    }
    return res


async def get_brands_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Brands)
    query = query.filter(and_(models.Brands.id == id))

    brands_one = query.first()

    brands_one = (
        (brands_one.to_dict() if hasattr(brands_one, "to_dict") else vars(brands_one))
        if brands_one
        else brands_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brands_one": brands_one},
    }
    return res


async def post_brands(
    request: Request,
    db: Session,
    raw_data: schemas.PostBrands,
):
    name: str = raw_data.name
    description: str = raw_data.description
    logo_url: str = raw_data.logo_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "logo_url": logo_url,
        "description": description,
        "created_at_dt": created_at_dt,
    }
    new_brands = models.Brands(**record_to_be_added)
    db.add(new_brands)
    db.commit()
    db.refresh(new_brands)
    brands_inserted_record = new_brands.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brands_inserted_record": brands_inserted_record},
    }
    return res


async def put_brands_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBrandsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    description: str = raw_data.description
    logo_url: str = raw_data.logo_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Brands)
    query = query.filter(and_(models.Brands.id == id))
    brands_edited_record = query.first()

    if brands_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "logo_url": logo_url,
            "description": description,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(brands_edited_record, key, value)

        db.commit()

        db.refresh(brands_edited_record)

        brands_edited_record = (
            brands_edited_record.to_dict()
            if hasattr(brands_edited_record, "to_dict")
            else vars(brands_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brands_edited_record": brands_edited_record},
    }
    return res


async def delete_brands_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Brands)
    query = query.filter(and_(models.Brands.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        brands_deleted = record_to_delete.to_dict()
    else:
        brands_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brands_deleted": brands_deleted},
    }
    return res


async def post_product_skin_types(
    request: Request,
    db: Session,
    raw_data: schemas.PostProductSkinTypes,
):
    product_id: Union[int, float] = raw_data.product_id
    skin_type: str = raw_data.skin_type

    record_to_be_added = {"skin_type": skin_type, "product_id": product_id}
    new_product_skin_types = models.ProductSkinTypes(**record_to_be_added)
    db.add(new_product_skin_types)
    db.commit()
    db.refresh(new_product_skin_types)
    product_skin_types_inserted_record = new_product_skin_types.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "product_skin_types_inserted_record": product_skin_types_inserted_record
        },
    }
    return res


async def get_review_photos(
    request: Request,
    db: Session,
):

    query = db.query(models.ReviewPhotos)

    review_photos_all = query.all()
    review_photos_all = (
        [new_data.to_dict() for new_data in review_photos_all]
        if review_photos_all
        else review_photos_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"review_photos_all": review_photos_all},
    }
    return res


async def get_review_photos_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReviewPhotos)
    query = query.filter(and_(models.ReviewPhotos.id == id))

    review_photos_one = query.first()

    review_photos_one = (
        (
            review_photos_one.to_dict()
            if hasattr(review_photos_one, "to_dict")
            else vars(review_photos_one)
        )
        if review_photos_one
        else review_photos_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"review_photos_one": review_photos_one},
    }
    return res


async def put_product_skin_types_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductSkinTypesId,
):
    id: str = raw_data.id
    product_id: Union[int, float] = raw_data.product_id
    skin_type: str = raw_data.skin_type

    query = db.query(models.ProductSkinTypes)
    query = query.filter(and_(models.ProductSkinTypes.id == id))
    product_skin_types_edited_record = query.first()

    if product_skin_types_edited_record:
        for key, value in {
            "id": id,
            "skin_type": skin_type,
            "product_id": product_id,
        }.items():
            setattr(product_skin_types_edited_record, key, value)

        db.commit()

        db.refresh(product_skin_types_edited_record)

        product_skin_types_edited_record = (
            product_skin_types_edited_record.to_dict()
            if hasattr(product_skin_types_edited_record, "to_dict")
            else vars(product_skin_types_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_skin_types_edited_record": product_skin_types_edited_record},
    }
    return res


async def post_review_photos(
    request: Request,
    db: Session,
    raw_data: schemas.PostReviewPhotos,
):
    review_id: Union[int, float] = raw_data.review_id
    photo_url: str = raw_data.photo_url
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "photo_url": photo_url,
        "review_id": review_id,
        "sort_order": sort_order,
        "created_at_dt": created_at_dt,
    }
    new_review_photos = models.ReviewPhotos(**record_to_be_added)
    db.add(new_review_photos)
    db.commit()
    db.refresh(new_review_photos)
    review_photos_inserted_record = new_review_photos.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"review_photos_inserted_record": review_photos_inserted_record},
    }
    return res


async def post_promotions(
    request: Request,
    db: Session,
    raw_data: schemas.PostPromotions,
):
    title: str = raw_data.title
    description: str = raw_data.description
    banner_image_url: str = raw_data.banner_image_url
    starts_at_dt: str = convert_to_datetime(raw_data.starts_at_dt)
    ends_at_dt: str = convert_to_datetime(raw_data.ends_at_dt)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "is_active": is_active,
        "ends_at_dt": ends_at_dt,
        "description": description,
        "starts_at_dt": starts_at_dt,
        "created_at_dt": created_at_dt,
        "banner_image_url": banner_image_url,
    }
    new_promotions = models.Promotions(**record_to_be_added)
    db.add(new_promotions)
    db.commit()
    db.refresh(new_promotions)
    promotions_inserted_record = new_promotions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promotions_inserted_record": promotions_inserted_record},
    }
    return res


async def get_product_tags(
    request: Request,
    db: Session,
):

    query = db.query(models.ProductTags)

    product_tags_all = query.all()
    product_tags_all = (
        [new_data.to_dict() for new_data in product_tags_all]
        if product_tags_all
        else product_tags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_tags_all": product_tags_all},
    }
    return res


async def put_promotions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPromotionsId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    description: str = raw_data.description
    banner_image_url: str = raw_data.banner_image_url
    starts_at_dt: str = convert_to_datetime(raw_data.starts_at_dt)
    ends_at_dt: str = convert_to_datetime(raw_data.ends_at_dt)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Promotions)
    query = query.filter(and_(models.Promotions.id == id))
    promotions_edited_record = query.first()

    if promotions_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "is_active": is_active,
            "ends_at_dt": ends_at_dt,
            "description": description,
            "starts_at_dt": starts_at_dt,
            "created_at_dt": created_at_dt,
            "banner_image_url": banner_image_url,
        }.items():
            setattr(promotions_edited_record, key, value)

        db.commit()

        db.refresh(promotions_edited_record)

        promotions_edited_record = (
            promotions_edited_record.to_dict()
            if hasattr(promotions_edited_record, "to_dict")
            else vars(promotions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promotions_edited_record": promotions_edited_record},
    }
    return res


async def get_product_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductTags)
    query = query.filter(and_(models.ProductTags.id == id))

    product_tags_one = query.first()

    product_tags_one = (
        (
            product_tags_one.to_dict()
            if hasattr(product_tags_one, "to_dict")
            else vars(product_tags_one)
        )
        if product_tags_one
        else product_tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_tags_one": product_tags_one},
    }
    return res


async def post_product_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostProductTags,
):
    product_id: Union[int, float] = raw_data.product_id
    tag: str = raw_data.tag

    record_to_be_added = {"tag": tag, "product_id": product_id}
    new_product_tags = models.ProductTags(**record_to_be_added)
    db.add(new_product_tags)
    db.commit()
    db.refresh(new_product_tags)
    product_tags_inserted_record = new_product_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_tags_inserted_record": product_tags_inserted_record},
    }
    return res


async def get_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    reviews_one = query.first()

    reviews_one = (
        (
            reviews_one.to_dict()
            if hasattr(reviews_one, "to_dict")
            else vars(reviews_one)
        )
        if reviews_one
        else reviews_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_one": reviews_one},
    }
    return res


async def post_reviews(
    request: Request,
    db: Session,
    raw_data: schemas.PostReviews,
):
    product_id: Union[int, float] = raw_data.product_id
    user_id: Union[int, float] = raw_data.user_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    verified_purchase: Union[int, float] = raw_data.verified_purchase
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "rating": rating,
        "comment": comment,
        "user_id": user_id,
        "product_id": product_id,
        "created_at_dt": created_at_dt,
        "verified_purchase": verified_purchase,
    }
    new_reviews = models.Reviews(**record_to_be_added)
    db.add(new_reviews)
    db.commit()
    db.refresh(new_reviews)
    reviews_inserted_record = new_reviews.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_inserted_record": reviews_inserted_record},
    }
    return res


async def put_reviews_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReviewsId,
):
    id: str = raw_data.id
    product_id: Union[int, float] = raw_data.product_id
    user_id: Union[int, float] = raw_data.user_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    verified_purchase: Union[int, float] = raw_data.verified_purchase
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))
    reviews_edited_record = query.first()

    if reviews_edited_record:
        for key, value in {
            "id": id,
            "rating": rating,
            "comment": comment,
            "user_id": user_id,
            "product_id": product_id,
            "created_at_dt": created_at_dt,
            "verified_purchase": verified_purchase,
        }.items():
            setattr(reviews_edited_record, key, value)

        db.commit()

        db.refresh(reviews_edited_record)

        reviews_edited_record = (
            reviews_edited_record.to_dict()
            if hasattr(reviews_edited_record, "to_dict")
            else vars(reviews_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_edited_record": reviews_edited_record},
    }
    return res


async def delete_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reviews_deleted = record_to_delete.to_dict()
    else:
        reviews_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_deleted": reviews_deleted},
    }
    return res


async def post_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostCategories,
):
    name: str = raw_data.name
    parent_category_id: Union[int, float] = raw_data.parent_category_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "created_at_dt": created_at_dt,
        "parent_category_id": parent_category_id,
    }
    new_categories = models.Categories(**record_to_be_added)
    db.add(new_categories)
    db.commit()
    db.refresh(new_categories)
    categories_inserted_record = new_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_inserted_record": categories_inserted_record},
    }
    return res


async def put_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCategoriesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    parent_category_id: Union[int, float] = raw_data.parent_category_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))
    categories_edited_record = query.first()

    if categories_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "created_at_dt": created_at_dt,
            "parent_category_id": parent_category_id,
        }.items():
            setattr(categories_edited_record, key, value)

        db.commit()

        db.refresh(categories_edited_record)

        categories_edited_record = (
            categories_edited_record.to_dict()
            if hasattr(categories_edited_record, "to_dict")
            else vars(categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_edited_record": categories_edited_record},
    }
    return res


async def delete_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        categories_deleted = record_to_delete.to_dict()
    else:
        categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_deleted": categories_deleted},
    }
    return res


async def post_cart_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostCartItems,
):
    user_id: Union[int, float] = raw_data.user_id
    session_id: str = raw_data.session_id
    product_id: Union[int, float] = raw_data.product_id
    quantity: Union[int, float] = raw_data.quantity
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "quantity": quantity,
        "product_id": product_id,
        "session_id": session_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_cart_items = models.CartItems(**record_to_be_added)
    db.add(new_cart_items)
    db.commit()
    db.refresh(new_cart_items)
    cart_items_inserted_record = new_cart_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cart_items_inserted_record": cart_items_inserted_record},
    }
    return res


async def put_cart_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCartItemsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    session_id: str = raw_data.session_id
    product_id: Union[int, float] = raw_data.product_id
    quantity: Union[int, float] = raw_data.quantity
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.CartItems)
    query = query.filter(and_(models.CartItems.id == id))
    cart_items_edited_record = query.first()

    if cart_items_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "quantity": quantity,
            "product_id": product_id,
            "session_id": session_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(cart_items_edited_record, key, value)

        db.commit()

        db.refresh(cart_items_edited_record)

        cart_items_edited_record = (
            cart_items_edited_record.to_dict()
            if hasattr(cart_items_edited_record, "to_dict")
            else vars(cart_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cart_items_edited_record": cart_items_edited_record},
    }
    return res


async def delete_cart_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CartItems)
    query = query.filter(and_(models.CartItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        cart_items_deleted = record_to_delete.to_dict()
    else:
        cart_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cart_items_deleted": cart_items_deleted},
    }
    return res


async def delete_product_skin_types_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductSkinTypes)
    query = query.filter(and_(models.ProductSkinTypes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        product_skin_types_deleted = record_to_delete.to_dict()
    else:
        product_skin_types_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_skin_types_deleted": product_skin_types_deleted},
    }
    return res


async def put_review_photos_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReviewPhotosId,
):
    id: str = raw_data.id
    review_id: Union[int, float] = raw_data.review_id
    photo_url: str = raw_data.photo_url
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ReviewPhotos)
    query = query.filter(and_(models.ReviewPhotos.id == id))
    review_photos_edited_record = query.first()

    if review_photos_edited_record:
        for key, value in {
            "id": id,
            "photo_url": photo_url,
            "review_id": review_id,
            "sort_order": sort_order,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(review_photos_edited_record, key, value)

        db.commit()

        db.refresh(review_photos_edited_record)

        review_photos_edited_record = (
            review_photos_edited_record.to_dict()
            if hasattr(review_photos_edited_record, "to_dict")
            else vars(review_photos_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"review_photos_edited_record": review_photos_edited_record},
    }
    return res


async def delete_review_photos_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReviewPhotos)
    query = query.filter(and_(models.ReviewPhotos.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        review_photos_deleted = record_to_delete.to_dict()
    else:
        review_photos_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"review_photos_deleted": review_photos_deleted},
    }
    return res


async def get_wishlists(
    request: Request,
    db: Session,
):

    query = db.query(models.Wishlists)

    wishlists_all = query.all()
    wishlists_all = (
        [new_data.to_dict() for new_data in wishlists_all]
        if wishlists_all
        else wishlists_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlists_all": wishlists_all},
    }
    return res


async def get_wishlists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Wishlists)
    query = query.filter(and_(models.Wishlists.id == id))

    wishlists_one = query.first()

    wishlists_one = (
        (
            wishlists_one.to_dict()
            if hasattr(wishlists_one, "to_dict")
            else vars(wishlists_one)
        )
        if wishlists_one
        else wishlists_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlists_one": wishlists_one},
    }
    return res


async def delete_wishlist_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WishlistNotifications)
    query = query.filter(and_(models.WishlistNotifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        wishlist_notifications_deleted = record_to_delete.to_dict()
    else:
        wishlist_notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlist_notifications_deleted": wishlist_notifications_deleted},
    }
    return res


async def delete_promotions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Promotions)
    query = query.filter(and_(models.Promotions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        promotions_deleted = record_to_delete.to_dict()
    else:
        promotions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promotions_deleted": promotions_deleted},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    skin_type: str = raw_data.skin_type
    skin_concerns: str = raw_data.skin_concerns
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "skin_type": skin_type,
            "created_at_dt": created_at_dt,
            "skin_concerns": skin_concerns,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def put_product_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductTagsId,
):
    id: str = raw_data.id
    product_id: Union[int, float] = raw_data.product_id
    tag: str = raw_data.tag

    query = db.query(models.ProductTags)
    query = query.filter(and_(models.ProductTags.id == id))
    product_tags_edited_record = query.first()

    if product_tags_edited_record:
        for key, value in {"id": id, "tag": tag, "product_id": product_id}.items():
            setattr(product_tags_edited_record, key, value)

        db.commit()

        db.refresh(product_tags_edited_record)

        product_tags_edited_record = (
            product_tags_edited_record.to_dict()
            if hasattr(product_tags_edited_record, "to_dict")
            else vars(product_tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_tags_edited_record": product_tags_edited_record},
    }
    return res


async def delete_product_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductTags)
    query = query.filter(and_(models.ProductTags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        product_tags_deleted = record_to_delete.to_dict()
    else:
        product_tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_tags_deleted": product_tags_deleted},
    }
    return res


async def get_product_images(
    request: Request,
    db: Session,
):

    query = db.query(models.ProductImages)

    product_images_all = query.all()
    product_images_all = (
        [new_data.to_dict() for new_data in product_images_all]
        if product_images_all
        else product_images_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_all": product_images_all},
    }
    return res


async def get_product_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductImages)
    query = query.filter(and_(models.ProductImages.id == id))

    product_images_one = query.first()

    product_images_one = (
        (
            product_images_one.to_dict()
            if hasattr(product_images_one, "to_dict")
            else vars(product_images_one)
        )
        if product_images_one
        else product_images_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_one": product_images_one},
    }
    return res


async def post_product_images(
    request: Request,
    db: Session,
    raw_data: schemas.PostProductImages,
):
    product_id: Union[int, float] = raw_data.product_id
    image_url: str = raw_data.image_url
    sort_order: Union[int, float] = raw_data.sort_order
    is_primary: Union[int, float] = raw_data.is_primary
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "image_url": image_url,
        "is_primary": is_primary,
        "product_id": product_id,
        "sort_order": sort_order,
        "created_at_dt": created_at_dt,
    }
    new_product_images = models.ProductImages(**record_to_be_added)
    db.add(new_product_images)
    db.commit()
    db.refresh(new_product_images)
    product_images_inserted_record = new_product_images.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_inserted_record": product_images_inserted_record},
    }
    return res


async def put_product_images_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductImagesId,
):
    id: str = raw_data.id
    product_id: Union[int, float] = raw_data.product_id
    image_url: str = raw_data.image_url
    sort_order: Union[int, float] = raw_data.sort_order
    is_primary: Union[int, float] = raw_data.is_primary
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ProductImages)
    query = query.filter(and_(models.ProductImages.id == id))
    product_images_edited_record = query.first()

    if product_images_edited_record:
        for key, value in {
            "id": id,
            "image_url": image_url,
            "is_primary": is_primary,
            "product_id": product_id,
            "sort_order": sort_order,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(product_images_edited_record, key, value)

        db.commit()

        db.refresh(product_images_edited_record)

        product_images_edited_record = (
            product_images_edited_record.to_dict()
            if hasattr(product_images_edited_record, "to_dict")
            else vars(product_images_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_edited_record": product_images_edited_record},
    }
    return res


async def delete_product_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductImages)
    query = query.filter(and_(models.ProductImages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        product_images_deleted = record_to_delete.to_dict()
    else:
        product_images_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_deleted": product_images_deleted},
    }
    return res


async def post_wishlists(
    request: Request,
    db: Session,
    raw_data: schemas.PostWishlists,
):
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "product_id": product_id,
        "created_at_dt": created_at_dt,
    }
    new_wishlists = models.Wishlists(**record_to_be_added)
    db.add(new_wishlists)
    db.commit()
    db.refresh(new_wishlists)
    wishlists_inserted_record = new_wishlists.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlists_inserted_record": wishlists_inserted_record},
    }
    return res


async def put_wishlists_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWishlistsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Wishlists)
    query = query.filter(and_(models.Wishlists.id == id))
    wishlists_edited_record = query.first()

    if wishlists_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "product_id": product_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(wishlists_edited_record, key, value)

        db.commit()

        db.refresh(wishlists_edited_record)

        wishlists_edited_record = (
            wishlists_edited_record.to_dict()
            if hasattr(wishlists_edited_record, "to_dict")
            else vars(wishlists_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlists_edited_record": wishlists_edited_record},
    }
    return res


async def delete_wishlists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Wishlists)
    query = query.filter(and_(models.Wishlists.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        wishlists_deleted = record_to_delete.to_dict()
    else:
        wishlists_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlists_deleted": wishlists_deleted},
    }
    return res
