from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

# --- Department ---
class DepartmentBase(BaseModel):
    DEPT_ID: int
    NAME: str
    INFO: Optional[str] = None

class DepartmentCreate(DepartmentBase):
    pass

class DepartmentResponse(DepartmentBase):
    class Config:
        orm_mode = True

# --- Worker ---
class WorkerBase(BaseModel):
    NAME: str
    DEPT_ID: int
    ADDRESS: Optional[str] = None
    INFORMATION: Optional[str] = None

class WorkerCreate(WorkerBase):
    WORKERS_ID: int 

class WorkerResponse(WorkerBase):
    WORKERS_ID: int
    class Config:
        orm_mode = True

# --- Good ---
class GoodBase(BaseModel):
    GOOD_ID: int
    NAME: str
    PRICE: float
    QUANTITY: int
    PRODUCER: Optional[str] = None
    DEPT_ID: int
    DESCRIPTION: Optional[str] = None

class GoodCreate(GoodBase):
    pass

class GoodResponse(GoodBase):
    class Config:
        orm_mode = True

# --- Sale ---
class SaleBase(BaseModel):
    CHECK_NO: int
    GOOD_ID: int
    QUANTITY: int

class SaleCreate(SaleBase):
    pass

class SaleResponse(SaleBase):
    SALE_ID: int
    DATE_SALE: datetime
    class Config:
        orm_mode = True


class SaleProcedureRequest(BaseModel):
    good_id: int
    check_no: int
    quantity: int

class DiscountRequest(BaseModel):
    discount: int

