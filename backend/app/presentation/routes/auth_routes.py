"""Routes Autentikasi: register, login, me."""

from fastapi import APIRouter, Depends, Request, status

from app.business_logic.services.audit_service import AuditService
from app.business_logic.services.auth_service import AuthService
from app.models.entities import User
from app.presentation.dependencies import (
    get_audit_service,
    get_auth_service,
    get_client_ip,
    get_current_user,
)
from app.schemas.auth import TokenResponse, UserLoginRequest, UserRegisterRequest, UserResponse

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(
    payload: UserRegisterRequest,
    request: Request,
    auth_service: AuthService = Depends(get_auth_service),
    audit_service: AuditService = Depends(get_audit_service),
) -> TokenResponse:
    user, token = auth_service.register(payload.name, payload.email, payload.password)
    audit_service.log_activity(
        ip_address=get_client_ip(request),
        endpoint="/api/auth/register",
        method="POST",
        status_code=201,
        action="USER_REGISTER",
        user_id=user.id,
        details={"email": user.email},
    )
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.post("/login", response_model=TokenResponse, status_code=status.HTTP_200_OK)
def login(
    payload: UserLoginRequest,
    request: Request,
    auth_service: AuthService = Depends(get_auth_service),
    audit_service: AuditService = Depends(get_audit_service),
) -> TokenResponse:
    user, token = auth_service.login(payload.email, payload.password)
    audit_service.log_activity(
        ip_address=get_client_ip(request),
        endpoint="/api/auth/login",
        method="POST",
        status_code=200,
        action="USER_LOGIN",
        user_id=user.id,
        details={"email": user.email},
    )
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.get("/me", response_model=UserResponse, status_code=status.HTTP_200_OK)
def me(current_user: User = Depends(get_current_user)) -> UserResponse:
    return UserResponse.model_validate(current_user)
