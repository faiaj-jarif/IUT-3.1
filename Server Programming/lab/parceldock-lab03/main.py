import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select
from sqlalchemy.exc import IntegrityError
from database import create_db_and_tables, get_session
from auth import (hash_password, verify_password, create_access_token, get_current_user)
from models import User, Parcel
from schemas import (UserCreate, UserPublic, Token,ParcelCreate, ParcelUpdate, ParcelStatusUpdate)

DEFAULT_ROLE = os.environ["DEFAULT_ROLE"]
if DEFAULT_ROLE not in {"student", "resident"}:
    raise ValueError("Invalid default role")

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield

app = FastAPI(lifespan=lifespan)

@app.post("/register", response_model=UserPublic, status_code=201)
def register(data: UserCreate, session: Session = Depends(get_session)):
    user = User(email=data.email.strip().lower(),
                password_hash=hash_password(data.password),
                role=DEFAULT_ROLE)

    session.add(user)
    try:
        session.commit()

    except IntegrityError:
        session.rollback()
        raise HTTPException(409, "Email already registered")

    session.refresh(user)
    return user

@app.post("/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends(),
          session: Session = Depends(get_session)):
    email = form.username.strip().lower()
    user = session.exec(select(User).where(User.email == email)).first()
    
    if user is None or not verify_password(form.password, user.password_hash):
        raise HTTPException(401, "Invalid credentials",
                            headers={"WWW-Authenticate": "Bearer"})

    return {"access_token": create_access_token(user.id),
            "token_type": "bearer"}

@app.get("/me", response_model=UserPublic)
def read_profile(current_user: User = Depends(get_current_user)):
    return current_user


@app.post("/parcels", response_model=Parcel, status_code=201)
def create_parcel(data: ParcelCreate, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):

    if current_user.role != "staff":
        raise HTTPException(403, "Staff only")
    
    recipient = session.get(User, data.recipient_id)
    if recipient is None or recipient.role != "student":
        raise HTTPException(404, "Student recipient not found")
    
    record = Parcel(**data.model_dump())
    session.add(record)
    
    try:
        session.commit()
    
    except IntegrityError:
        session.rollback()
        raise HTTPException(409, "Tracking number already used")
    
    session.refresh(record)
    return record
    
@app.get("/parcels", response_model=list[Parcel])
def list_parcels(current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):

    if current_user.role == "staff":
        return session.exec(select(Parcel)).all()
    
    if current_user.role == "student":
        return session.exec(select(Parcel).where(Parcel.recipient_id == current_user.id)).all()
    
    raise HTTPException(403, "Forbidden")

def _get_parcel_or_404(session: Session, parcel_id: int) -> Parcel:

    record = session.get(Parcel, parcel_id)
    if record is None:
        raise HTTPException(404, "Parcel not found")
    
    return record


def _save_parcel(session: Session, record: Parcel) -> Parcel:
    
    session.add(record)
    session.commit()
    session.refresh(record)
    
    return record


@app.get("/parcels/{parcel_id}", response_model=Parcel)
def read_parcel(parcel_id: int, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):

    record = _get_parcel_or_404(session, parcel_id)
    if current_user.role == "staff":
        return record
    
    if current_user.role == "student" and record.recipient_id == current_user.id:
        return record
    
    raise HTTPException(403, "Forbidden")


@app.put("/parcels/{parcel_id}", response_model=Parcel)
def update_parcel(parcel_id: int, data: ParcelUpdate, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):

    if current_user.role != "staff":
        raise HTTPException(403, "Staff only")
    
    record = _get_parcel_or_404(session, parcel_id)
    record.courier = data.courier
    record.description = data.description
    
    return _save_parcel(session, record)


@app.post("/parcels/{parcel_id}/status", response_model=Parcel)
def update_status(parcel_id: int, data: ParcelStatusUpdate, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):

    if current_user.role != "staff":
        raise HTTPException(403, "Staff only")
    
    record = _get_parcel_or_404(session, parcel_id)
    record.status = data.status

    return _save_parcel(session, record)