from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.container import Container
from app.application.Files.routes.FileRoutes import router as files_router
from app.application.Users.routes.UserRoutes import router as auth_router

app = FastAPI(title="HTTP FILE SERVER")

# -- Inicializar container --
container = Container()

# -- Activar CORS para toda la red local --
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],      
    allow_credentials=True,     
    allow_methods=["*"],        
    allow_headers=["*"],       
)


# -- Incluir router --
app.include_router(files_router, prefix="/files", tags=["Files"])
app.include_router(auth_router, prefix="/auth", tags=["Auth"])
