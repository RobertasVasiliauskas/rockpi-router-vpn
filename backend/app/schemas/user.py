from pydantic import BaseModel


class UserBase(BaseModel):
	username: str


class UserLogin(UserBase):
	password: str

class UserDevice(BaseModel):
    device_id: str
    device_name: str
    mac_address: str
    ip_address: str
    rx_bytes: int | None = None
    tx_bytes: int | None = None
    connected_time: int | None = None


