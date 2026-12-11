from src.mappers.base import DataMapper
from src.models import (
    Product as ProductModel,
    ProductReview as ProductReviewModel,
    Warehouse as WarehouseModel,
    WarehouseAddress as WarehouseAddressModel,
    User as UserModel,
    Achievement as AchievementModel,
    UserAchievement as UserAchievementModel,
)
from src.schemas.product_review import ProductReview as ProductReviewSchema
from src.schemas.products import Product as ProductSchema
from src.schemas.warehouses import Warehouse as WarehouseSchema
from src.schemas.warehouses_addresses import WarehouseAddress as WarehouseAddressSchema
from src.schemas.users import User as UserSchema
from src.schemas.achievements import Achievement as AchievementSchema


class ProductReviewDataMapper(DataMapper):
    db_model = ProductReviewModel
    schema = ProductReviewSchema


class ProductDataMapper(DataMapper):
    db_model = ProductModel
    schema = ProductSchema
    nested_mappers = {"product_reviews": ProductReviewDataMapper}


class WarehouseAddressDataMapper(DataMapper):
    db_model = WarehouseAddressModel
    schema = WarehouseAddressSchema


class WarehouseDataMapper(DataMapper):
    db_model = WarehouseModel
    schema = WarehouseSchema
    nested_mappers = {"warehouse_address": WarehouseAddressDataMapper}


class AchievementDataMapper(DataMapper):
    db_model = AchievementModel
    schema = AchievementSchema


class UserDataMapper(DataMapper):
    db_model = UserModel
    schema = UserSchema

    association_mappers = {
        "achievements": (
            "user_achievements",
            UserAchievementModel,
            "achievement",
            AchievementDataMapper,
        )
    }