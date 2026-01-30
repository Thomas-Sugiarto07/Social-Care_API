from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.user import UserCreate, UserResponse, Token
from app.models.user import User
from app.models.role import Role
from app.models.user_role import UserRole
from app.core.security import verify_password, get_password_hash, create_access_token, create_refresh_token, decode_token
from app.services.audit_service import log_audit
from datetime import timedelta
import logging

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_in: UserCreate, request: Request, db: Session = Depends(get_db)):
    """
    Register a new user.
    
    Example request body:
    ```json
    {
        "email": "user@example.com",
        "password": "password123",
        "full_name": "John Doe",
        "phone": "+1234567890",
        "is_living_alone": true,
        "timezone": "Asia/Jakarta",
        "preferred_checkin_time": "09:00"
    }
    ```
    
    Minimal required fields:
    ```json
    {
        "email": "user@example.com",
        "password": "password123",
        "full_name": "John Doe"
    }
    ```
    """
    try:
        # Log incoming request for debugging
        logger.info(f"Register attempt for email: {user_in.email}")
        
        # Check if user exists
        existing_user = db.query(User).filter(User.email == user_in.email).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Create user
        hashed_password = get_password_hash(user_in.password)
        user = User(
            email=user_in.email,
            hashed_password=hashed_password,
            full_name=user_in.full_name,
            phone=user_in.phone,
            is_living_alone=user_in.is_living_alone,
            timezone=user_in.timezone,
            preferred_checkin_time=user_in.preferred_checkin_time
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
        # Assign default USER role
        user_role = db.query(Role).filter(Role.name == "USER").first()
        if user_role:
            user_role_assignment = UserRole(user_id=user.id, role_id=user_role.id)
            db.add(user_role_assignment)
            db.commit()
        
        log_audit(db, user.id, "register", "user", {"email": user.email})
        
        logger.info(f"User registered successfully: {user.email}")
        return user
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )


@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    Login with email and password.
    
    Use form-data (not JSON):
    - username: your email
    - password: your password
    
    Or test in Swagger UI with the "Try it out" button.
    """
    try:
        user = db.query(User).filter(User.email == form_data.username).first()
        
        if not user or not verify_password(form_data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password"
            )
        
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Inactive user"
            )
        
        # Get user roles
        user_roles = db.query(Role).join(UserRole).filter(UserRole.user_id == user.id).all()
        role_names = [role.name for role in user_roles]
        
        access_token = create_access_token(data={"sub": str(user.id), "roles": role_names})
        refresh_token = create_refresh_token(data={"sub": str(user.id)})
        
        log_audit(db, user.id, "login", "auth", {"email": user.email})
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed"
        )


@router.post("/refresh", response_model=Token)
def refresh_token(refresh_token: str, db: Session = Depends(get_db)):
    """
    Refresh access token using refresh token.
    
    Send as query parameter or request body:
    ```
    POST /api/v1/auth/refresh?refresh_token=YOUR_REFRESH_TOKEN
    ```
    """
    payload = decode_token(refresh_token)
    
    if payload is None or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
    
    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == int(user_id)).first()
    
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user"
        )
    
    user_roles = db.query(Role).join(UserRole).filter(UserRole.user_id == user.id).all()
    role_names = [role.name for role in user_roles]
    
    new_access_token = create_access_token(data={"sub": str(user.id), "roles": role_names})
    new_refresh_token = create_refresh_token(data={"sub": str(user.id)})
    
    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer"
    }