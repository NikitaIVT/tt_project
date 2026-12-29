from typing import TypeVar
from pydantic import BaseModel

from src.models import Base


DBModelType = TypeVar("DBModelType", bound=Base)
SchemaType = TypeVar("SchemaType", bound=BaseModel)


class DataMapper:
    db_model: type[DBModelType]
    schema: type[SchemaType]
    nested_mappers: dict[str, type["DataMapper"]] = {}
    association_mappers: dict[str, tuple[str, type[Base], str, type["DataMapper"]]] = {}

    @classmethod
    def map_to_db_model(cls, data: SchemaType) -> DBModelType:
        data_dict = data.model_dump()

        for field, mapper in cls.nested_mappers.items():
            if field in data_dict:
                data_dict[field] = cls._map_nested_data(getattr(data, field), mapper)

        for field, (relation, association_model, target, mapper) in cls.association_mappers.items():
            if field in data_dict:
                data_dict[relation] = [
                    association_model(**{target: mapper.map_to_db_model(item)})
                    for item in getattr(data, field)
                ]
                data_dict.pop(field)

        return cls.db_model(**data_dict)

    @classmethod
    def _map_nested_data(cls, data, mapper):
        if isinstance(data, list):
            return [mapper.map_to_db_model(item) for item in data]

        if data is not None:
            return mapper.map_to_db_model(data)

        return None

    @classmethod
    def map_to_schema(cls, data: DBModelType, schema: type[SchemaType] | None = None) -> SchemaType:
        schema = schema or cls.schema

        if not cls.association_mappers:
            return schema.model_validate(data, from_attributes=True)

        schema_data = {}

        for field in schema.model_fields:
            if field in cls.association_mappers:
                relation, _, target, mapper = cls.association_mappers[field]

                schema_data[field] = [
                    mapper.map_to_schema(getattr(item, target))
                    for item in getattr(data, relation)
                ]
            else:
                schema_data[field] = getattr(data, field)

        return schema.model_validate(schema_data)

    @classmethod
    def map_to_schemas(cls, data: list[DBModelType], schema: type[SchemaType] | None = None) -> list[SchemaType]:
        schema = schema or cls.schema
        return [cls.map_to_schema(element, schema) for element in data]

    @classmethod
    def map_to_existing_model(cls, data: SchemaType, db_model: DBModelType) -> DBModelType:
        update_data = data.model_dump(exclude_unset=True)

        for key, value in update_data.items():
            if key in cls.association_mappers:
                if value is not None:
                    cls._map_association_to_existing_model(data, db_model, key)
                continue

            if key not in cls.nested_mappers:
                setattr(db_model, key, value)
                continue

            cls._map_nested_to_existing_model(data, db_model, key, value)

        return db_model

    @classmethod
    def _map_association_to_existing_model(cls, data: SchemaType, db_model: DBModelType, key: str):
        relation, association_model, target, mapper = cls.association_mappers[key]

        nested_data = getattr(data, key)

        associations = [
            association_model(**{target: mapper.map_to_db_model(item)})
            for item in nested_data
        ]

        setattr(db_model, relation, associations)

    @classmethod
    def _map_nested_to_existing_model(cls, data: SchemaType, db_model: DBModelType, key: str, value):
        mapper = cls.nested_mappers[key]
        existing_data = getattr(db_model, key)
        nested_data = getattr(data, key)

        if isinstance(value, list):
            cls._map_nested_list(nested_data, existing_data, mapper)
        else:
            cls._map_nested_model(nested_data, existing_data, db_model, key, mapper)

    @classmethod
    def _map_nested_list(cls, data: list, existing_data: list, mapper):
        existing_by_id = {item.id: item for item in existing_data}

        for item in data:
            existing_item = existing_by_id.get(item.id)

            if existing_item is None:
                existing_data.append(mapper.map_to_db_model(item))
            else:
                mapper.map_to_existing_model(item, existing_item)

    @classmethod
    def _map_nested_model(cls, data, existing_data, db_model: DBModelType, key: str, mapper):
        if existing_data is None:
            setattr(db_model, key, mapper.map_to_db_model(data))
        else:
            mapper.map_to_existing_model(data, existing_data)

    @classmethod
    def prepare_update_schema(cls, data: BaseModel, exclude_fields: set[str] | None = None) -> tuple[BaseModel, dict]:
        if exclude_fields is None:
            exclude_fields = set()
        update_data = data.model_dump(exclude_unset=True)

        excluded_data = {
            key: update_data.pop(key)
            for key in exclude_fields
            if key in update_data
        }

        return type(data).model_validate(update_data), excluded_data

    @classmethod
    def map_from_json(cls, data: str, schema: type[SchemaType] | None = None) -> SchemaType:
        schema = schema or cls.schema
        return schema.model_validate_json(data)
