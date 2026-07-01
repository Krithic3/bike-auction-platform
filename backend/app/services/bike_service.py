import json

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.models.bike import Bike
from app.schemas.bike import BikeCreate, BikeUpdate
from app.services.audit_service import create_audit_log
from app.utils.helpers import AppException, apply_sorting, paginate_query, serialize_images
from fastapi import status


class BikeService:
    def list_bikes(self, db: Session, page=1, page_size=20, sort_by="created_at", sort_order="desc", search=None):
        query = db.query(Bike)
        if search:
            pattern = f"%{search}%"
            query = query.filter(
                or_(Bike.make.ilike(pattern), Bike.model.ilike(pattern), Bike.description.ilike(pattern))
            )
        query = apply_sorting(query, Bike, sort_by, sort_order)
        items, meta = paginate_query(query, page, page_size)
        return items, meta

    def get_bike(self, db: Session, bike_id: int) -> Bike:
        bike = db.query(Bike).filter(Bike.id == bike_id).first()
        if not bike:
            raise AppException(status.HTTP_404_NOT_FOUND, "Bike not found", "not_found")
        return bike

    def create_bike(self, db: Session, data: BikeCreate, user_id: int) -> Bike:
        bike = Bike(**{**data.model_dump(), "images": serialize_images(data.images)})
        db.add(bike)
        db.commit()
        db.refresh(bike)
        create_audit_log(db, "bike_created", "bike", bike.id, user_id)
        return bike

    def update_bike(self, db: Session, bike_id: int, data: BikeUpdate, user_id: int) -> Bike:
        bike = self.get_bike(db, bike_id)
        update_data = data.model_dump(exclude_unset=True)
        if "images" in update_data and update_data["images"] is not None:
            update_data["images"] = serialize_images(update_data["images"])
        for key, value in update_data.items():
            setattr(bike, key, value)
        db.commit()
        create_audit_log(db, "bike_updated", "bike", bike.id, user_id)
        return self.get_bike(db, bike_id)

    def delete_bike(self, db: Session, bike_id: int, user_id: int) -> None:
        bike = self.get_bike(db, bike_id)
        db.delete(bike)
        db.commit()
        create_audit_log(db, "bike_deleted", "bike", bike_id, user_id)
