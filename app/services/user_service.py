from app.core.security import hash_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserRegister


class UserService:

    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def register_user(
        self,
        user_data: UserRegister,
        profile_pic: str | None = None,
    ) -> User:
        
        existing_user = self.user_repository.get_by_email(
            user_data.useremail
        )

        if existing_user:
            raise ValueError("User with this email already exists")

        password_hash = hash_password(user_data.password)

        user = User(
            firstname=user_data.firstname,
            lastname=user_data.lastname,
            useremail=user_data.useremail,
            password_hash=password_hash,
            dob=user_data.dob,
            profile_pic=profile_pic,
        )

        return self.user_repository.create(user)
    