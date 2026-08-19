from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile


UPLOAD_DIR = Path("uploads/profile_pics")
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}
MAX_FILE_SIZE = 5 * 1024 * 1024


def save_profile_picture(
    profile_pic: UploadFile,
) -> str:

    extension = Path(
        profile_pic.filename or ""
    ).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, JPEG and PNG images are allowed",
        )

    file_content = profile_pic.file.read()

    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="Profile picture must not exceed 5 MB",
        )

    UPLOAD_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    file_name = f"{uuid4()}{extension}"

    file_path = UPLOAD_DIR / file_name

    with open(file_path, "wb") as file:
        file.write(file_content)

    return str(file_path)