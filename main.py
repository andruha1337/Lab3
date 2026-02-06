from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.responses import JSONResponse, Response
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Any
from database import get_db, engine, Base
import models
import schemas
import pyodbc
from sqlalchemy.exc import IntegrityError, ProgrammingError, DBAPIError



app = FastAPI(title="Shop Database API", description="API for Lab 3 Server Solutions", version="1.0.0")


@app.exception_handler(DBAPIError)
async def db_exception_handler(request: Request, exc: DBAPIError):

    error_str = str(exc.orig)
    if "RAISERROR" in error_str or "trigger" in error_str.lower() or "conflict" in error_str.lower():

        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": f"Database Error: {error_str}"},
        )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": f"Internal Server Error: {error_str}"},
    )


@app.post("/departments/", response_model=schemas.DepartmentResponse, tags=["Departments"])
def create_department(dept: schemas.DepartmentCreate, db: Session = Depends(get_db)):
    db_dept = models.Department(**dept.dict())
    db.add(db_dept)
    try:
        db.commit()
        db.refresh(db_dept)
        return db_dept
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Department already exists or invalid data")

@app.post("/departments/procedure", tags=["Departments"])
def create_department_proc(dept: schemas.DepartmentCreate, db: Session = Depends(get_db)):

    try:
        query = text("EXEC usp_insert_department :DeptId, :Name, :Info")
        db.execute(query, {"DeptId": dept.DEPT_ID, "Name": dept.NAME, "Info": dept.INFO})
        db.commit()
        return {"message": "Department created via stored procedure"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/departments/", response_model=List[schemas.DepartmentResponse], tags=["Departments"])
def read_departments(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(models.Department).order_by(models.Department.DEPT_ID).offset(skip).limit(limit).all()

@app.put("/departments/{dept_id}", response_model=schemas.DepartmentResponse, tags=["Departments"])
def update_department(dept_id: int, dept: schemas.DepartmentCreate, db: Session = Depends(get_db)):
    db_dept = db.query(models.Department).filter(models.Department.DEPT_ID == dept_id).first()
    if not db_dept:
        raise HTTPException(status_code=404, detail="Department not found")
    for key, value in dept.dict().items():
        setattr(db_dept, key, value)
    db.commit()
    db.refresh(db_dept)
    return db_dept

@app.delete("/departments/{dept_id}", tags=["Departments"])
def delete_department(dept_id: int, db: Session = Depends(get_db)):
    db_dept = db.query(models.Department).filter(models.Department.DEPT_ID == dept_id).first()
    if not db_dept:
        raise HTTPException(status_code=404, detail="Department not found")
    db.delete(db_dept)
    db.commit()
    return {"message": "Department deleted"}


@app.post("/workers/", response_model=schemas.WorkerResponse, tags=["Workers"])
def create_worker(worker: schemas.WorkerCreate, db: Session = Depends(get_db)):
    db_worker = models.Worker(**worker.dict())
    db.add(db_worker)
    db.commit()
    db.refresh(db_worker)
    return db_worker

@app.get("/workers/", response_model=List[schemas.WorkerResponse], tags=["Workers"])
def read_workers(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(models.Worker).order_by(models.Worker.WORKERS_ID).offset(skip).limit(limit).all()

@app.put("/workers/{worker_id}", response_model=schemas.WorkerResponse, tags=["Workers"])
def update_worker(worker_id: int, worker: schemas.WorkerCreate, db: Session = Depends(get_db)):
    db_worker = db.query(models.Worker).filter(models.Worker.WORKERS_ID == worker_id).first()
    if not db_worker:
        raise HTTPException(status_code=404, detail="Worker not found")
    for key, value in worker.dict().items():
        setattr(db_worker, key, value)
    db.commit()
    db.refresh(db_worker)
    return db_worker

@app.delete("/workers/{worker_id}", tags=["Workers"])
def delete_worker(worker_id: int, db: Session = Depends(get_db)):
    db_worker = db.query(models.Worker).filter(models.Worker.WORKERS_ID == worker_id).first()
    if not db_worker:
        raise HTTPException(status_code=404, detail="Worker not found")
    db.delete(db_worker)
    db.commit()
    return {"message": "Worker deleted"}


@app.post("/goods/", response_model=schemas.GoodResponse, tags=["Goods"])
def create_good(good: schemas.GoodCreate, db: Session = Depends(get_db)):
    db_good = models.Good(**good.dict())
    db.add(db_good)
    try:
        db.commit()
        db.refresh(db_good)
        return db_good
    except DBAPIError as e:
        db.rollback()
        raise e

@app.get("/goods/", response_model=List[schemas.GoodResponse], tags=["Goods"])
def read_goods(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(models.Good).order_by(models.Good.GOOD_ID).offset(skip).limit(limit).all()

@app.put("/goods/{good_id}", response_model=schemas.GoodResponse, tags=["Goods"])
def update_good(good_id: int, good: schemas.GoodCreate, db: Session = Depends(get_db)):
    db_good = db.query(models.Good).filter(models.Good.GOOD_ID == good_id).first()
    if not db_good:
        raise HTTPException(status_code=404, detail="Good not found")
    for key, value in good.dict().items():
        setattr(db_good, key, value)
    try:
        db.commit()
        db.refresh(db_good)
        return db_good
    except DBAPIError as e:
        db.rollback()
        raise e

@app.delete("/goods/{good_id}", tags=["Goods"])
def delete_good(good_id: int, db: Session = Depends(get_db)):
    db_good = db.query(models.Good).filter(models.Good.GOOD_ID == good_id).first()
    if not db_good:
        raise HTTPException(status_code=404, detail="Good not found")
    db.delete(db_good)
    db.commit()
    return {"message": "Good deleted"}

@app.post("/goods/{name}/discount", tags=["Goods"])
def set_good_discount(name: str, request: schemas.DiscountRequest, db: Session = Depends(get_db)):

    try:
        good = db.query(models.Good).filter(models.Good.NAME == name).first()
        if not good:
            raise HTTPException(status_code=404, detail="Good not found")

        query = text("EXEC usp_SetDiscount :Name, :Discount")
        db.execute(query, {"Name": name, "Discount": request.discount})
        db.commit()
        return {"message": f"Discount set for {name}"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/sales/", response_model=schemas.SaleResponse, tags=["Sales"])
def create_sale(sale: schemas.SaleCreate, db: Session = Depends(get_db)):
    max_id = db.execute(text("SELECT ISNULL(MAX(SALE_ID), 0) FROM Sales")).scalar()
    new_id = max_id + 1
    
    db_sale = models.Sale(SALE_ID=new_id, **sale.dict())
    db.add(db_sale)
    try:
        db.commit()
        db.refresh(db_sale)
        return db_sale
    except DBAPIError as e:
        db.rollback()
        raise e

@app.post("/sales/procedure", tags=["Sales"])
def create_sale_proc(sale: schemas.SaleProcedureRequest, db: Session = Depends(get_db)):

    try:
        query = text("EXEC usr_ins_sale :GoodId, :CheckNo, :Quantity")
        db.execute(query, {"GoodId": sale.good_id, "CheckNo": sale.check_no, "Quantity": sale.quantity})
        db.commit()
        return {"message": "Sale processed via stored procedure"}
    except DBAPIError as e:
        db.rollback()
        raise e

@app.get("/sales/", response_model=List[schemas.SaleResponse], tags=["Sales"])
def read_sales(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(models.Sale).order_by(models.Sale.SALE_ID).offset(skip).limit(limit).all()

@app.put("/sales/{sale_id}", response_model=schemas.SaleResponse, tags=["Sales"])
def update_sale(sale_id: int, sale: schemas.SaleCreate, db: Session = Depends(get_db)):
    db_sale = db.query(models.Sale).filter(models.Sale.SALE_ID == sale_id).first()
    if not db_sale:
        raise HTTPException(status_code=404, detail="Sale not found")
    for key, value in sale.dict().items():
        setattr(db_sale, key, value)
    try:
        db.commit()
        db.refresh(db_sale)
        return db_sale
    except DBAPIError as e:
        db.rollback()
        raise e

@app.delete("/sales/{sale_id}", tags=["Sales"])
def delete_sale(sale_id: int, db: Session = Depends(get_db)):
    db_sale = db.query(models.Sale).filter(models.Sale.SALE_ID == sale_id).first()
    if not db_sale:
        raise HTTPException(status_code=404, detail="Sale not found")
    db.delete(db_sale)
    db.commit()
    return {"message": "Sale deleted"}


@app.get("/analytics/below_avg_count", tags=["Analytics"])
def get_below_avg_count(db: Session = Depends(get_db)):

    try:
        result = db.execute(text("SELECT dbo.LESS_THAN_AVG()")).scalar()
        return {"count_below_avg": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/analytics/best_selling/{worker_name}", tags=["Analytics"])
def get_best_selling_for_worker(worker_name: str, db: Session = Depends(get_db)):

    try:
        query = text("SELECT BestSellingGood FROM dbo.fn_BestSellingGoodByWorker(:Name)")
        result = db.execute(query, {"Name": worker_name}).scalar()
        


        if result is None:
             result = "No sales found or worker does not exist"
             
        return {"worker": worker_name, "best_selling_good": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
