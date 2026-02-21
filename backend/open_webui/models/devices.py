import secrets
import time
import uuid
from typing import Optional

import bcrypt
from pydantic import BaseModel, ConfigDict
from sqlalchemy import BigInteger, Column, String

from open_webui.internal.db import Base, get_db


####################
# SQLAlchemy Model
####################


class Device(Base):
    __tablename__ = "device"

    id = Column(String, primary_key=True)
    user_id = Column(String, nullable=False)
    name = Column(String, nullable=True)
    secret_hash = Column(String, nullable=False)
    status = Column(String, nullable=False, default="pending")
    last_seen_at = Column(BigInteger, nullable=True)
    created_at = Column(BigInteger, nullable=False)
    updated_at = Column(BigInteger, nullable=False)


####################
# Pydantic Models
####################


class DeviceModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    name: Optional[str] = None
    status: str
    last_seen_at: Optional[int] = None
    created_at: int
    updated_at: int


class DeviceCreateResponse(BaseModel):
    id: str
    secret: str
    created_at: int


class DeviceCreateForm(BaseModel):
    name: Optional[str] = None


####################
# Database Access
####################


class DevicesTable:
    def create_device(self, user_id: str, name: Optional[str] = None) -> DeviceCreateResponse:
        with get_db() as db:
            device_id = str(uuid.uuid4())
            plain_secret = secrets.token_urlsafe(32)
            secret_hash = bcrypt.hashpw(plain_secret.encode(), bcrypt.gensalt()).decode()
            now = int(time.time())

            device = Device(
                id=device_id,
                user_id=user_id,
                name=name,
                secret_hash=secret_hash,
                status="pending",
                last_seen_at=None,
                created_at=now,
                updated_at=now,
            )
            db.add(device)
            db.commit()
            db.refresh(device)

            return DeviceCreateResponse(
                id=device_id,
                secret=plain_secret,
                created_at=now,
            )

    def get_devices_by_user_id(self, user_id: str) -> list[DeviceModel]:
        with get_db() as db:
            devices = db.query(Device).filter_by(user_id=user_id).all()
            return [DeviceModel.model_validate(d) for d in devices]

    def get_device_by_id(self, device_id: str) -> Optional[DeviceModel]:
        with get_db() as db:
            device = db.query(Device).filter_by(id=device_id).first()
            return DeviceModel.model_validate(device) if device else None

    def delete_device_by_id(self, device_id: str, user_id: str) -> bool:
        with get_db() as db:
            result = db.query(Device).filter_by(id=device_id, user_id=user_id).delete()
            db.commit()
            return result > 0

    def update_device_status(self, device_id: str, status: str) -> Optional[DeviceModel]:
        with get_db() as db:
            device = db.query(Device).filter_by(id=device_id).first()
            if device:
                device.status = status
                device.updated_at = int(time.time())
                if status == "connected":
                    device.last_seen_at = int(time.time())
                db.commit()
                db.refresh(device)
                return DeviceModel.model_validate(device)
            return None

    def verify_device_secret(self, device_id: str, secret: str) -> Optional[DeviceModel]:
        with get_db() as db:
            device = db.query(Device).filter_by(id=device_id).first()
            if device and bcrypt.checkpw(secret.encode(), device.secret_hash.encode()):
                return DeviceModel.model_validate(device)
            return None


Devices = DevicesTable()
