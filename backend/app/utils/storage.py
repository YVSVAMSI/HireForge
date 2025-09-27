import shutil, os
from fastapi import UploadFile

def save_uploaded_file(upload_file: UploadFile, dest_folder: str) -> str:
    filename = upload_file.filename
    dest = os.path.join(dest_folder, filename)
    with open(dest, "wb") as buffer:
        shutil.copyfileobj(upload_file.file, buffer)
    return dest