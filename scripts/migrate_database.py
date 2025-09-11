#!/usr/bin/env python3
"""
Script de migración para crear las tablas de archivos y carpetas.
Ejecuta este script para aplicar los cambios a la base de datos.
"""

import sys
import os

# Agregar el directorio raíz al path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine
from app.core.settings import settings
from app.core.database import Base

# Importar todos los modelos para que SQLAlchemy los reconozca
from app.infraestructure.database.models.userModel import UserModel
from app.infraestructure.database.models.folderModel import FolderModel
from app.infraestructure.database.models.fileModel import FileModel

def run_migration():
    """
    Ejecuta la migración creando todas las tablas definidas en los modelos.
    """
    print("🚀 Iniciando migración de base de datos...")
    
    # Crear el engine
    engine = create_engine(settings.postgres_url(), echo=True)
    
    try:
        print("📊 Creando tablas...")
        
        # Crear todas las tablas
        Base.metadata.create_all(bind=engine)
        
        print("✅ Migración completada exitosamente!")
        print("\n📋 Tablas creadas:")
        print("  - users")
        print("  - folders") 
        print("  - files")
        print("\n🔗 Relaciones configuradas:")
        print("  - folders.user_id -> users.user_id")
        print("  - folders.parent_folder_id -> folders.folder_id") 
        print("  - files.user_id -> users.user_id")
        print("  - files.folder_id -> folders.folder_id")
        
    except Exception as e:
        print(f"❌ Error durante la migración: {e}")
        return False
        
    return True

def check_tables():
    """
    Verifica que las tablas existan después de la migración.
    """
    from sqlalchemy import inspect
    
    engine = create_engine(settings.postgres_url())
    inspector = inspect(engine)
    
    print("\n🔍 Verificando tablas creadas:")
    tables = inspector.get_table_names()
    
    expected_tables = ['users', 'folders', 'files']
    for table in expected_tables:
        if table in tables:
            print(f"  ✅ {table}")
        else:
            print(f"  ❌ {table} - NO ENCONTRADA")
    
    return all(table in tables for table in expected_tables)

if __name__ == "__main__":
    print("🗄️  HTTPFileServer - Migración de Base de Datos")
    print("=" * 50)
    
    # Ejecutar migración
    if run_migration():
        # Verificar que todo esté correcto
        if check_tables():
            print("\n🎉 ¡Migración completada con éxito!")
        else:
            print("\n⚠️  Migración completada pero algunas tablas no se encontraron.")
    else:
        print("\n💥 La migración falló.")
        sys.exit(1)
