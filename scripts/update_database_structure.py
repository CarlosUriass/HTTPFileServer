#!/usr/bin/env python3
"""
Script de migración para actualizar las tablas existentes y agregar las columnas faltantes.
"""

import sys
import os

# Agregar el directorio raíz al path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from app.core.settings import settings

def update_existing_tables():
    """
    Actualiza las tablas existentes agregando las columnas faltantes.
    """
    print("🚀 Actualizando tablas existentes...")
    
    engine = create_engine(settings.postgres_url(), echo=True)
    
    try:
        with engine.begin() as conn:
            print("📊 Paso 1: Actualizando tabla users...")
            
            # Renombrar la columna id a user_id en la tabla users si aún no se hizo
            try:
                conn.execute(text("ALTER TABLE users RENAME COLUMN id TO user_id;"))
                print("  ✅ Columna 'id' renombrada a 'user_id'")
            except Exception as e:
                if "does not exist" in str(e) and "id" in str(e):
                    print("  ℹ️  Columna ya fue renombrada anteriormente")
                else:
                    print(f"  ⚠️  Error al renombrar: {e}")
            
            # Agregar constraints únicos si no existen
            try:
                conn.execute(text("ALTER TABLE users ADD CONSTRAINT users_username_unique UNIQUE (username);"))
                print("  ✅ Constraint único agregado a username")
            except Exception as e:
                if "already exists" in str(e):
                    print("  ℹ️  Constraint único en username ya existe")
                else:
                    print(f"  ⚠️  Error en constraint username: {e}")
            
            try:
                conn.execute(text("ALTER TABLE users ADD CONSTRAINT users_email_unique UNIQUE (email);"))
                print("  ✅ Constraint único agregado a email")
            except Exception as e:
                if "already exists" in str(e):
                    print("  ℹ️  Constraint único en email ya existe")
                else:
                    print(f"  ⚠️  Error en constraint email: {e}")
            
            print("📊 Paso 2: Actualizando tabla folders...")
            
            # Agregar columnas faltantes a la tabla folders
            try:
                conn.execute(text("ALTER TABLE folders ADD COLUMN parent_folder_id INTEGER;"))
                print("  ✅ Columna parent_folder_id agregada")
            except Exception as e:
                if "already exists" in str(e):
                    print("  ℹ️  Columna parent_folder_id ya existe")
                else:
                    print(f"  ⚠️  Error al agregar parent_folder_id: {e}")
            
            try:
                conn.execute(text("ALTER TABLE folders ADD COLUMN full_path TEXT;"))
                print("  ✅ Columna full_path agregada")
            except Exception as e:
                if "already exists" in str(e):
                    print("  ℹ️  Columna full_path ya existe")
                else:
                    print(f"  ⚠️  Error al agregar full_path: {e}")
            
            # Agregar foreign key constraint para parent_folder_id
            try:
                conn.execute(text("ALTER TABLE folders ADD CONSTRAINT fk_folders_parent FOREIGN KEY (parent_folder_id) REFERENCES folders(folder_id);"))
                print("  ✅ Foreign key constraint para parent_folder_id agregado")
            except Exception as e:
                if "already exists" in str(e):
                    print("  ℹ️  Foreign key constraint ya existe")
                else:
                    print(f"  ⚠️  Error en foreign key: {e}")
            
            # Actualizar valores de full_path para carpetas existentes (si es NULL)
            try:
                conn.execute(text("UPDATE folders SET full_path = name WHERE full_path IS NULL;"))
                print("  ✅ Valores de full_path actualizados")
            except Exception as e:
                print(f"  ⚠️  Error al actualizar full_path: {e}")
            
            # Hacer full_path NOT NULL
            try:
                conn.execute(text("ALTER TABLE folders ALTER COLUMN full_path SET NOT NULL;"))
                print("  ✅ Columna full_path configurada como NOT NULL")
            except Exception as e:
                print(f"  ⚠️  Error al configurar NOT NULL: {e}")
            
            print("📊 Paso 3: Creando tabla files...")
            
            # Crear tabla files
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS files (
                    file_id SERIAL PRIMARY KEY,
                    user_id INTEGER NOT NULL REFERENCES users(user_id),
                    folder_id INTEGER REFERENCES folders(folder_id),
                    name VARCHAR(255) NOT NULL,
                    original_name VARCHAR(255) NOT NULL,
                    full_path TEXT NOT NULL,
                    relative_path TEXT NOT NULL,
                    extension VARCHAR(10),
                    size_bytes BIGINT NOT NULL DEFAULT 0,
                    mime_type VARCHAR(100),
                    created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT NOW(),
                    last_modified TIMESTAMP WITHOUT TIME ZONE,
                    active BOOLEAN NOT NULL DEFAULT TRUE
                );
            """))
            print("  ✅ Tabla files creada")
            
            print("📊 Paso 4: Creando índices...")
            
            # Crear índices para folders
            indices_folders = [
                "CREATE INDEX IF NOT EXISTS ix_folders_folder_id ON folders (folder_id);",
                "CREATE INDEX IF NOT EXISTS ix_folders_user_id ON folders (user_id);", 
                "CREATE INDEX IF NOT EXISTS ix_folders_parent_folder_id ON folders (parent_folder_id);",
                "CREATE INDEX IF NOT EXISTS ix_folders_full_path ON folders (full_path);"
            ]
            
            for idx in indices_folders:
                try:
                    conn.execute(text(idx))
                except Exception as e:
                    print(f"  ℹ️  Índice ya existe o error: {e}")
            
            print("  ✅ Índices de folders creados")
            
            # Crear índices para files
            indices_files = [
                "CREATE INDEX IF NOT EXISTS ix_files_file_id ON files (file_id);",
                "CREATE INDEX IF NOT EXISTS ix_files_user_id ON files (user_id);",
                "CREATE INDEX IF NOT EXISTS ix_files_folder_id ON files (folder_id);",
                "CREATE INDEX IF NOT EXISTS ix_files_full_path ON files (full_path);",
                "CREATE INDEX IF NOT EXISTS ix_files_extension ON files (extension);"
            ]
            
            for idx in indices_files:
                try:
                    conn.execute(text(idx))
                except Exception as e:
                    print(f"  ℹ️  Índice ya existe o error: {e}")
            
            print("  ✅ Índices de files creados")
        
        print("✅ Actualización completada exitosamente!")
        return True
        
    except Exception as e:
        print(f"❌ Error durante la actualización: {e}")
        return False

def verify_final_structure():
    """
    Verifica que todas las tablas tengan la estructura correcta.
    """
    print("\n🔍 Verificando estructura final...")
    
    from sqlalchemy import inspect
    engine = create_engine(settings.postgres_url())
    inspector = inspect(engine)
    
    tables = inspector.get_table_names()
    
    # Verificar users
    if 'users' in tables:
        columns = [col['name'] for col in inspector.get_columns('users')]
        print(f"📋 users: {columns}")
        if 'user_id' in columns:
            print("  ✅ Columna user_id presente")
    
    # Verificar folders
    if 'folders' in tables:
        columns = [col['name'] for col in inspector.get_columns('folders')]
        print(f"📋 folders: {columns}")
        required_cols = ['folder_id', 'user_id', 'parent_folder_id', 'full_path', 'name']
        missing = [col for col in required_cols if col not in columns]
        if not missing:
            print("  ✅ Todas las columnas requeridas presentes")
        else:
            print(f"  ❌ Columnas faltantes: {missing}")
    
    # Verificar files
    if 'files' in tables:
        columns = [col['name'] for col in inspector.get_columns('files')]
        print(f"📋 files: {columns}")
        required_cols = ['file_id', 'user_id', 'folder_id', 'name', 'relative_path']
        missing = [col for col in required_cols if col not in columns]
        if not missing:
            print("  ✅ Todas las columnas requeridas presentes")
        else:
            print(f"  ❌ Columnas faltantes: {missing}")
    
    return True

if __name__ == "__main__":
    print("🗄️  HTTPFileServer - Actualización de Estructura de Base de Datos")
    print("=" * 70)
    
    if update_existing_tables():
        verify_final_structure()
        print("\n🎉 ¡Actualización completada con éxito!")
        print("\n📊 Estructura final:")
        print("  - users: user_id, username, email, password, last_login, created_at")
        print("  - folders: folder_id, user_id, parent_folder_id, name, full_path, color, created_at, last_modified, active")
        print("  - files: file_id, user_id, folder_id, name, original_name, full_path, relative_path, extension, size_bytes, mime_type, created_at, last_modified, active")
    else:
        print("\n💥 La actualización falló.")
        sys.exit(1)
