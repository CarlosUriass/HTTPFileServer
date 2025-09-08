from pydantic import BaseModel


class LoginDTO(BaseModel):
    email: str
    password: str

class LoginResponseDTO(BaseModel):
    access_token: str

class RegisterDTO(BaseModel):
    username: str
    email: str
    password: str