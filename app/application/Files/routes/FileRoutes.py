from fastapi import APIRouter, UploadFile, File
from app.core.container import Container

container = Container()
files_controller = container.files_controller() 

router = APIRouter()

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    return await files_controller.upload(file)

@router.delete("/delete")
async def delete_file(file: str):
    return await files_controller.delete(file)


@router.get("/download/{file_name}")
async def download_file(file_name: str):
    return await files_controller.download(file_name)