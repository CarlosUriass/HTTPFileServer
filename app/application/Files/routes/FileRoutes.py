from fastapi import APIRouter, UploadFile, File, Depends
from app.core.container import Container
from app.core.security import get_current_user

container = Container()
files_controller = container.files_controller() 

router = APIRouter()

@router.post("/upload")
async def upload_file(file: UploadFile = File(...), username: str = Depends(get_current_user)):
    return await files_controller.upload(file, username)

@router.get("/download/{file_name}")
async def download_file(file_name: str, username: str = Depends(get_current_user)):
    return await files_controller.download(file_name, username)

@router.get("/list")
async def listFiles(username: str = Depends(get_current_user)):
    return await files_controller.listFiles(username)

@router.get("/list/{extention}")
async def listFiles(extention:str, username: str = Depends(get_current_user)):
    return await files_controller.listFiles(username, extention)

@router.delete("/delete/{file_name}")
async def delete_file(file_name: str, username: str = Depends(get_current_user)):
    return await files_controller.delete(file_name, username)

@router.post("/folder/{folder_name}")
async def create_folder(folder_name: str, username: str = Depends(get_current_user)):
    return await files_controller.createFolder(username, folder_name)

@router.get("/folders/list")
async def get_folders(username: str = Depends(get_current_user)):
    return await files_controller.listFolders(username)
