#Step1:Import Database objects 

from database import init_db, Appointment, get_db
import datetime as dt 
from pydantic import BaseModel
from fastapi import FastAPI , HTTPException , Depends, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session 
from sqlalchemy import select 
import uvicorn 

init_db()

#step3:Create Data contracts using Pydantic models

class AppointmentRequest(BaseModel):
    patient_name:str
    reason:str
    start_time:dt.datetime



class AppointmentResponse(BaseModel):
    id :int
    patient_name : str
    reason : str | None
    start_time : dt.datetime
    canceled : bool
    created_at : dt.datetime
    
class CancelAppointmentRequest(BaseModel):
    patient_name:str
    date:dt.date


class CancelAppointmentResponse(BaseModel):
    canceled_count:int

class ListAppointmentsRequest(BaseModel):
    date: dt.date

class DoctorAvailabilityResponse(BaseModel):
    available: bool
    booked_slots: int
    
#Step2:Create FastAPI applications and pseudo code 


app = FastAPI()

@app.middleware("http")
async def log_requests(request: Request, call_next):
    body = await request.body()
    print(f"\n--- Incoming request ---")
    print(f"{request.method} {request.url.path}")
    if body:
        print(f"Body: {body.decode()}")
    response = await call_next(request)
    print(f"Response status: {response.status_code}")
    return response

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    print(f"Validation error on {request.url.path}: {exc.errors()}")
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors()}
    )

#schedule appt 
@app.post("/schedule_appointment/")
def schedule_appointment(request:AppointmentRequest, db:Session=Depends(get_db)):
    #logic to schedule appointment , write row to database 
    new_appointment = Appointment(
        patient_name=request.patient_name,
        reason=request.reason,
        start_time=request.start_time
     )

    db.add(new_appointment)
    db.commit()
    db.refresh(new_appointment)

    new_appointment_return_object = AppointmentResponse(
        id=new_appointment.id,
        patient_name=new_appointment.patient_name,
        reason=new_appointment.reason,
        start_time=new_appointment.start_time,
        canceled=new_appointment.canceled,
        created_at=new_appointment.created_at
    )

    return new_appointment_return_object



#cancel appt 
@app.post("/cancel_appointment/")
def cancel_appointment(request:CancelAppointmentRequest, db:Session=Depends(get_db)):

    #logic to cancel appointment , update row in database 
    start_dt = dt.datetime.combine(request.date , dt.time.min)
    end_dt = start_dt + dt.timedelta(days=1)

    result = db.execute(
        select(Appointment)
        .where(Appointment.patient_name == request.patient_name)
        .where(Appointment.start_time >= start_dt)
        .where(Appointment.start_time < end_dt)
        .where(Appointment.canceled==False)
    
    )

    appointments = result.scalars().all()

    if not appointments:
        raise HTTPException(status_code=404 , detail="No matching appointment for the details found in our system")
    for appointment in appointments:
        appointment.canceled=True
    
    db.commit()

    return CancelAppointmentResponse(canceled_count=len(appointments))

    


#list appt
@app.post("/list_appointments/")
def list_appointments(request: ListAppointmentsRequest, db: Session = Depends(get_db)):
    #logic to list appointments , query database, read rows from database 
    start_dt = dt.datetime.combine(request.date , dt.time.min)
    end_dt = start_dt + dt.timedelta(days=1)
    result = db.execute(
        select(Appointment)
        .where(Appointment.canceled==False)
        .order_by(Appointment.start_time.asc())
        .where(Appointment.start_time >= start_dt)
        .where(Appointment.start_time < end_dt)
    ) 

    booked_appointments=[]

    for appointment in result.scalars().all():
        appointment_obj = AppointmentResponse(
            id=appointment.id,
            patient_name=appointment.patient_name,
            reason=appointment.reason,
            start_time=appointment.start_time,
            canceled=appointment.canceled,
            created_at=appointment.created_at
        )

        booked_appointments.append(appointment_obj)


    return booked_appointments


if __name__ == "__main__":
    uvicorn.run("backend:app" , host="127.0.0.1", port=4444 , reload=True)




#step3:Create Data contracts using Pydantic models




#step4:Write actual code in the endpoints 
#step4 done now 


#step5:Streamlit dashboard testing(Just for testing)






