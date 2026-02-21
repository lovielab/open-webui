import time
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel

from open_webui.models.devices import DeviceCreateForm, DeviceCreateResponse, DeviceModel, Devices
from open_webui.utils.auth import get_verified_user

router = APIRouter()


####################
# User-facing Endpoints
####################


@router.post("", response_model=DeviceCreateResponse)
async def create_device(
    form_data: DeviceCreateForm,
    user=Depends(get_verified_user),
):
    return Devices.create_device(user_id=user.id, name=form_data.name)


@router.get("", response_model=list[DeviceModel])
async def list_devices(user=Depends(get_verified_user)):
    return Devices.get_devices_by_user_id(user.id)


@router.delete("/{device_id}", response_model=bool)
async def delete_device(device_id: str, user=Depends(get_verified_user)):
    deleted = Devices.delete_device_by_id(device_id=device_id, user_id=user.id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found or not owned by user",
        )
    return True


####################
# Device-facing Endpoint
####################


class DeviceAuthForm(BaseModel):
    device_id: str
    secret: str


class DeviceAuthResponse(BaseModel):
    status: str


@router.post("/{device_id}/authenticate", response_model=DeviceAuthResponse)
async def authenticate_device(device_id: str, form_data: DeviceAuthForm):
    if form_data.device_id != device_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="device_id in path and body must match",
        )

    device = Devices.verify_device_secret(device_id=device_id, secret=form_data.secret)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid device credentials",
        )

    Devices.update_device_status(device_id=device_id, status="connected")
    return DeviceAuthResponse(status="authenticated")
