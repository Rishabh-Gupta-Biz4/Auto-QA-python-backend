from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import Optional, Generic, TypeVar, Type, List, Any
from datetime import datetime
from app.models.user import User
from app.utils.password import hash_password, verify_password
from app.utils.decorators import log_execution_time

T = TypeVar('T')


class BaseRepository(Generic[T]):
    def __init__(self, model: Type[T], db: Session):
        self.model = model
        self.db = db
    
    def get_by_id(self, id: int) -> Optional[T]:
        return self.db.query(self.model).filter(self.model.id == id).first()
    
    def get_all(self, skip: int = 0, limit: int = 100) -> List[T]:
        return self.db.query(self.model).offset(skip).limit(limit).all()
    
    def create(self, obj_in: Any) -> T:
        db_obj = self.model(**obj_in)
        self.db.add(db_obj)
        self.db.commit()
        self.db.refresh(db_obj)
        return db_obj
    
    def update(self, id: int, obj_in: Any) -> Optional[T]:
        db_obj = self.get_by_id(id)
        if db_obj:
            for key, value in obj_in.items():
                if value is not None:
                    setattr(db_obj, key, value)
            self.db.commit()
            self.db.refresh(db_obj)
        return db_obj
    
    def delete(self, id: int) -> bool:
        db_obj = self.get_by_id(id)
        if db_obj:
            self.db.delete(db_obj)
            self.db.commit()
            return True
        return False


class AuthRepository(BaseRepository[User]):
    def __init__(self, db: Session):
        super().__init__(User, db)
    
    @log_execution_time
    async def get_user_by_email(self, email: str) -> Optional[User]:
        return self.db.query(User).filter(User.email == email).first()
    
    @log_execution_time
    async def create_user(self, name: str, email: str, password: str, role: str = "qa_engineer") -> User:
        hashed_password = hash_password(password)
        user = User(
            name=name,
            email=email,
            password=hashed_password,
            role=role,
            is_active=True,
            email_verified=False
        )
        try:
            self.db.add(user)
            self.db.commit()
            self.db.refresh(user)
            return user
        except IntegrityError:
            self.db.rollback()
            raise ValueError("User with this email already exists")
    
    @log_execution_time
    async def authenticate_user(self, email: str, password: str) -> Optional[User]:
        user = await self.get_user_by_email(email)
        if not user:
            return None
        if not verify_password(password, user.password):
            return None
        return user
    
    async def update_last_login(self, user_id: int) -> None:
        user = self.get_by_id(user_id)
        if user:
            user.last_login = datetime.utcnow()
            self.db.commit()
    
    async def update_profile(self, user_id: int, update_data: dict) -> Optional[User]:
        return self.update(user_id, update_data)
