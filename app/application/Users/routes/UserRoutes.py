from fastapi import APIRouter
from app.application.Users.DTO.UserDTO import LoginDTO, RegisterDTO
from app.core.container import Container

container = Container()
users_controller = container.users_controller()

router = APIRouter()

@router.post("/login")
async def login(loginDTO: LoginDTO):
    return await users_controller.login(loginDTO)

@router.post("/register")
async def register(registerDTO: RegisterDTO):
    return await users_controller.register(registerDTO)