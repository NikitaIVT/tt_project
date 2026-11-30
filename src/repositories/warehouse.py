from src.models.warehouse import Warehouse as WarehouseModel
from src.models.warehouse_address import WarehouseAddress as WarehouseAddressModel
from src.repositories.base import BaseRepository


class ProductsRepository(BaseRepository):
    model = WarehouseModel
    warehouse_address_model = WarehouseAddressModel