from datetime import date, datetime

from pydantic import BaseModel, EmailStr, Field, field_validator


class UserRegister(BaseModel):
    firstname: str = Field(
        min_length=2,
        max_length=100
    )

    lastname: str = Field(
        min_length=2,
        max_length=100
    )

    useremail: EmailStr
    password: str
    dob: date

    @field_validator("firstname", "lastname")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Name cannot be empty")

        return value

    @field_validator("useremail")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if len(value) < 8:
            raise ValueError(
                "Password must be at least 8 characters long"
            )

        if len(value) > 128:
            raise ValueError(
                "Password must not exceed 128 characters"
            )

        if not any(char.isupper() for char in value):
            raise ValueError(
                "Password must contain at least one uppercase letter"
            )

        if not any(char.islower() for char in value):
            raise ValueError(
                "Password must contain at least one lowercase letter"
            )

        if not any(char.isdigit() for char in value):
            raise ValueError(
                "Password must contain at least one number"
            )

        if not any(not char.isalnum() for char in value):
            raise ValueError(
                "Password must contain at least one special character"
            )

        if value != value.strip():
            raise ValueError(
                "Password must not start or end with spaces"
            )

        return value

    @field_validator("dob")
    @classmethod
    def validate_dob(cls, value: date) -> date:
        today = date.today()

        if value > today:
            raise ValueError(
                "Date of birth cannot be in the future"
            )

        age = today.year - value.year

        if (today.month, today.day) < (value.month, value.day):
            age -= 1

        if age < 13:
            raise ValueError(
                "User must be at least 13 years old"
            )

        if age > 120:
            raise ValueError(
                "Invalid date of birth"
            )

        return value


class UserLogin(BaseModel):
    useremail: EmailStr
    password: str

    @field_validator("useremail")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()

class ForgotPasswordRequest(BaseModel):
    useremail: EmailStr

    @field_validator("useremail")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()


class ResetPasswordRequest(BaseModel):
    useremail: EmailStr
    otp: str
    new_password: str

    @field_validator("useremail")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()

    @field_validator("otp")
    @classmethod
    def validate_otp(cls, value: str) -> str:
        if not value.isdigit() or len(value) != 6:
            raise ValueError("OTP must be a 6-digit number")

        return value

    @field_validator("new_password")
    @classmethod
    def validate_new_password(cls, value: str) -> str:
        if len(value) < 8:
            raise ValueError(
                "Password must be at least 8 characters long"
            )

        if len(value) > 128:
            raise ValueError(
                "Password must not exceed 128 characters"
            )

        if not any(char.isupper() for char in value):
            raise ValueError(
                "Password must contain at least one uppercase letter"
            )

        if not any(char.islower() for char in value):
            raise ValueError(
                "Password must contain at least one lowercase letter"
            )

        if not any(char.isdigit() for char in value):
            raise ValueError(
                "Password must contain at least one number"
            )

        if not any(not char.isalnum() for char in value):
            raise ValueError(
                "Password must contain at least one special character"
            )

        if value != value.strip():
            raise ValueError(
                "Password must not start or end with spaces"
            )

        return value

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    access_token_expires_in: int
    refresh_token_expires_in: int

    user: dict


class UserResponse(BaseModel):
    id: int
    firstname: str
    lastname: str
    useremail: EmailStr
    dob: date
    profile_pic: str | None
    created_at: datetime
    updated_at: datetime

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class AccessTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    access_token_expires_in: int