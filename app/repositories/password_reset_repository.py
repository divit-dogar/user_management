

from sqlalchemy.orm import Session

from app.models.password_reset import PasswordResetOTP


class PasswordResetRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        otp: PasswordResetOTP,
    ) -> PasswordResetOTP:
        self.db.add(otp)
        self.db.commit()
        self.db.refresh(otp)

        return otp

    def get_latest_active_otp(
        self,
        user_id: int,
    ) -> PasswordResetOTP | None:
        return (
            self.db.query(PasswordResetOTP)
            .filter(
                PasswordResetOTP.user_id == user_id,
                PasswordResetOTP.is_used == False,
            )
            
            .order_by(
                PasswordResetOTP.created_at.desc()
            )
           .first()
        )

    def mark_as_used(
        self,
        otp: PasswordResetOTP,
    ) -> PasswordResetOTP:
        otp.is_used = True

        self.db.commit()
        self.db.refresh(otp)

        return otp

    def increment_attempts(
        self,
        otp: PasswordResetOTP,
    ) -> PasswordResetOTP:
        otp.attempts += 1

        self.db.commit()
        self.db.refresh(otp)

        return otp

    def delete_user_otps(
        self,
        user_id: int,
    ) -> None:
        self.db.query(PasswordResetOTP).filter(
            PasswordResetOTP.user_id == user_id
        ).delete()

        self.db.commit()