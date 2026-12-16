from uuid import UUID

from sqlalchemy import select, update, inspect, Sequence
from sqlalchemy.orm import selectinload, with_loader_criteria

from src.models import Product as ProductModel, ProductReview as ProductReviewModel
from src.repositories.base import BaseRepository


class ProductsRepository(BaseRepository):
    model = ProductModel
    review_model = ProductReviewModel

    def _get_all_options(self) -> Sequence:
        return (
            selectinload(
                self.model.product_reviews.and_(
                    self.review_model.is_deleted.is_not(True),
                )
            ),
        )

    async def get_by_id(self, uuid: UUID, filters: dict | None = None) -> ProductModel | None:
        stmt = select(self.model).where(self.model.id == uuid)

        if filters is not None:
            stmt = stmt.options(
                selectinload(
                    self.model.product_reviews.and_(
                        *filters.values()
                    )
                )
            )
        else:
            stmt = stmt.options(
                selectinload(self.model.product_reviews),
                with_loader_criteria(
                    self.review_model,
                    self.review_model.is_deleted.is_not(True),
                ),
            )

        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()

    async def update(
            self,
            data: ProductModel,
            product_reviews: list[ProductReviewModel] | None = None,
    ) -> ProductModel | None:
        updated_product = await super().update(data)

        if updated_product is None or not product_reviews:
            return updated_product
        updates = []

        for review in product_reviews:
            state = inspect(review)

            values = {
                attr.key: getattr(review, attr.key)
                for attr in state.mapper.column_attrs
                if state.attrs[attr.key].history.has_changes()
            }
            if values:
                values["id"] = review.id
                updates.append(values)

        if not updates:
            return updated_product

        stmt = (
            update(self.review_model)
            .where(
                self.review_model.product_id == data.id,
                self.review_model.is_deleted.is_not(True),
            )
            .execution_options(synchronize_session=False)
        )

        await self.session.execute(stmt, updates)
        await self.session.refresh(updated_product, ["product_reviews"])

        return updated_product

    async def delete(self, data: ProductModel) -> ProductModel:
        data.is_deleted = True
        for review in data.product_reviews:
            review.is_deleted = True
        await self.session.flush()
        return data
