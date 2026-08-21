from datetime import date, datetime, timedelta, timezone
from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
)
from pydantic import ValidationError

from app.api.dependencies import get_user_repository
from app.core.security import (
    create_access_token,
    create_refresh_token,
    generate_otp,
    hash_password,
    verify_password,
    verify_refresh_token,

)
from app.models.password_reset import PasswordResetOTP
from app.repositories.password_reset_repository import (
    PasswordResetRepository,
)
from app.repositories.user_repository import UserRepository
from app.schemas.user import (
    AccessTokenResponse,
    ForgotPasswordRequest,
    RefreshTokenRequest,
    ResetPasswordRequest,
    TokenResponse,
    UserLogin,
    UserRegister,
    UserResponse,
)
from app.services.user_service import UserService
from app.utils.file_handler import save_profile_picture


router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


# =========================
# User Registration
# =========================

@router.post(
    "/register",
    response_model=UserResponse,
)
def register_user(
    firstname: Annotated[str, Form(...)],
    lastname: Annotated[str, Form(...)],
    useremail: Annotated[str, Form(...)],
    password: Annotated[str, Form(...)],
    dob: Annotated[date, Form(...)],
    profile_pic: Annotated[
        UploadFile,
        File(description="Profile picture"),
    ],
    user_repository: Annotated[
        UserRepository,
        Depends(get_user_repository),
    ],
):
    try:
        user_data = UserRegister(
            firstname=firstname,
            lastname=lastname,
            useremail=useremail,
            password=password,
            dob=dob,
        )

    except ValidationError as exc:
        error = exc.errors()[0]

        raise HTTPException(
            status_code=422,
            detail=error["msg"],
        )

    print("PROFILE PIC:", profile_pic)
    print("FILENAME:", profile_pic.filename)
    print("CONTENT TYPE:", profile_pic.content_type)

    profile_pic_path = save_profile_picture(profile_pic)

    print("PROFILE PIC PATH:", profile_pic_path)

    user_service = UserService(
        user_repository=user_repository
    )

    return user_service.register_user(
        user_data=user_data,
        profile_pic=profile_pic_path,
    )


# =========================
# User Login
# =========================

@router.post(
    "/login",
    response_model=TokenResponse,
)
def login_user(
    login_data: UserLogin,
    user_repository: Annotated[
        UserRepository,
        Depends(get_user_repository),
    ],
):
    user = user_repository.get_by_email(
        login_data.useremail
    )

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    password_valid = verify_password(
        login_data.password,
        user.password_hash,
    )

    if not password_valid:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    access_token = create_access_token(
        user_id=user.id,
        firstname=user.firstname,
        lastname=user.lastname,
        dob=user.dob.isoformat(),
    )

    refresh_token = create_refresh_token(
        user_id=user.id,
    )

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        access_token_expires_in=120,
        refresh_token_expires_in=86400,
        user={
            "firstname": user.firstname,
            "lastname": user.lastname,
            "dob": user.dob.isoformat(),
        },
    )

@router.post(
    "/refresh-token",
    response_model=AccessTokenResponse,
)
def refresh_access_token(
    request: RefreshTokenRequest,
    user_repository: Annotated[
        UserRepository,
        Depends(get_user_repository),
    ],
):
    try:
        payload = verify_refresh_token(
            request.refresh_token
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=401,
            detail=str(exc),
        )

    user_id = int(payload["sub"])

    user = user_repository.get_by_id(user_id)

    if not user:
        raise HTTPException(
            status_code=401,
            detail="User not found",
        )

    access_token = create_access_token(
        user_id=user.id,
        firstname=user.firstname,
        lastname=user.lastname,
        dob=user.dob.isoformat(),
    )

    return AccessTokenResponse(
        access_token=access_token,
        token_type="bearer",
        access_token_expires_in=120,
    )


# =========================
# Forgot Password - Send OTP
# =========================

@router.post(
    "/forgot-password",
)
def forgot_password(
    request: ForgotPasswordRequest,
    user_repository: Annotated[
        UserRepository,
        Depends(get_user_repository),
    ],
):
    user = user_repository.get_by_email(
        request.useremail
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    # Generate 6-digit OTP
    otp = generate_otp()

    # Hash OTP before storing
    otp_hash = hash_password(otp)

    # OTP expires after 5 minutes
    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=5
    ) 

    otp_repository = PasswordResetRepository(
        user_repository.db
    )

    # Remove previous OTPs
    otp_repository.delete_user_otps(
        user.id
    )

    otp_record = PasswordResetOTP(
        user_id=user.id,
        otp_hash=otp_hash,
        expires_at=expires_at,
        attempts=0,
        is_used=False,
    )

    otp_repository.create(otp_record)

    # Development only
    print(
        f"PASSWORD RESET OTP for "
        f"{request.useremail}: {otp}"
    )

    return {
        "message": "OTP sent successfully"
    }



# Reset Password - Verify OTP


@router.post(
    "/reset-password",
)
def reset_password(
    request: ResetPasswordRequest,
    user_repository: Annotated[
        UserRepository,
        Depends(get_user_repository),
    ],
):
    # 1. Find user
    user = user_repository.get_by_email(
        request.useremail
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    otp_repository = PasswordResetRepository(
        user_repository.db
    )

    # 2. Get latest unused OTP
    otp_record = otp_repository.get_latest_active_otp(
        user.id
    )

    if not otp_record:
        raise HTTPException(
            status_code=400,
            detail="OTP not found or already used",
        )

    # 3. Check OTP expiry
    now = datetime.now(timezone.utc)

    expires_at = otp_record.expires_at

    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(
            tzinfo=timezone.utc
        )

    if now > expires_at:
        raise HTTPException(
            status_code=400,
            detail="OTP has expired",
        )

    # 4. Check maximum attempts
    if otp_record.attempts >= 3:
        raise HTTPException(
            status_code=400,
            detail="Maximum OTP attempts exceeded",
        )

    # 5. Verify OTP
    otp_valid = verify_password(
        request.otp,
        otp_record.otp_hash,
    )

    if not otp_valid:
        otp_repository.increment_attempts(
            otp_record
        )

        raise HTTPException(
            status_code=400,
            detail="Invalid OTP",
        )

    # Check new password is different
    # from the current password
    if verify_password(
        request.new_password,
        user.password_hash,
    ):
        raise HTTPException(
            status_code=400,
            detail="New password must be different from old password",
        )

    # 7. Hash new password
    user.password_hash = hash_password(
        request.new_password
    )

    # 8. Mark OTP as used
    otp_record.is_used = True

    # 9. Save password change
    user_repository.db.commit()
    user_repository.db.refresh(user)

    return {
        "message": "Password reset successfully"
    }