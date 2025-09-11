#!/usr/bin/env python3
"""
Script de migración para actualizar la tabla users existente y crear las nuevas tablas.
"""

import sys
import os

# Agregar el directorio raíz al path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from app.core.settings import settings

def migrate_existing_database():
    """
    Migra la base de datos existente actualizando la tabla users y creando las nuevas tablas.
    """
    print("🚀 Iniciando migración de base de datos existente...")
    
    engine = create_engine(settings.postgres_url(), echo=True)
    
    try:
        with engine.begin() as conn:
            print("📊 Paso 1: Actualizando tabla users...")
            
            # Renombrar la columna id a user_id en la tabla users
            conn.execute(text("ALTER TABLE users RENAME COLUMN id TO user_id;"))
            print("  ✅ Columna 'id' renombrada a 'user_id'")
            
            # Agregar constraints si no existen
            try:
                conn.execute(text("ALTER TABLE users ADD CONSTRAINT users_username_unique UNIQUE (username);"))
                print("  ✅ Constraint único agregado a username")
            except Exception as e:
                if "already exists" in str(e):
                    print("  ℹ️  Constraint único en username ya existe")
                else:
                    raise e
            
            try:
                conn.execute(text("ALTER TABLE users ADD CONSTRAINT users_email_unique UNIQUE (email);"))
                print("  ✅ Constraint único agregado a email")
            except Exception as e:
                if "already exists" in str(e):
                    print("  ℹ️  Constraint único en email ya existe")
                else:
                    raise e
            
            print("📊 Paso 2: Creando tabla folders...")
            
            # Crear tabla folders
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS folders (
                    folder_id SERIAL PRIMARY KEY,
                    user_id INTEGER NOT NULL REFERENCES users(user_id),
                    parent_folder_id INTEGER REFERENCES folders(folder_id),
                    name VARCHAR(255) NOT NULL,
                    full_path TEXT NOT NULL,
                    color VARCHAR(20) NOT NULL DEFAULT 'blue',
                    created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT NOW(),
                    last_modified TIMESTAMP WITHOUT TIME ZONE,
                    active BOOLEAN NOT NULL DEFAULT TRUE
                );
            """))
            print("  ✅ Tabla folders creada")
            
            # Crear índices para folders
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_folders_folder_id ON folders (folder_id);"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_folders_user_id ON folders (user_id);"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_folders_parent_folder_id ON folders (parent_folder_id);"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_folders_full_path ON folders (full_path);"))
            print("  ✅ Índices de folders creados")
            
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
            
            # Crear índices para files
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_files_file_id ON files (file_id);"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_files_user_id ON files (user_id);"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_files_folder_id ON files (folder_id);"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_files_full_path ON files (full_path);"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_files_extension ON files (extension);"))
            print("  ✅ Índices de files creados")
        
        print("✅ Migración completada exitosamente!")
        return True
        
    except Exception as e:
        print(f"❌ Error durante la migración: {e}")
        return False

def verify_migration():
    """
    Verifica que la migración se haya completado correctamente.
    """
    print("\n🔍 Verificando migración...")
    
    from sqlalchemy import inspect
    engine = create_engine(settings.postgres_url())
    inspector = inspect(engine)
    
    # Verificar tablas
    tables = inspector.get_table_names()
    expected_tables = ['users', 'folders', 'files']
    
    print("📋 Tablas encontradas:")
    for table in expected_tables:
        if table in tables:
            print(f"  ✅ {table}")
            
            # Verificar columnas específicas
            columns = inspector.get_columns(table)
            column_names = [col['name'] for col in columns]
            
            if table == 'users' and 'user_id' in column_names:
                print(f"    ✅ Columna user_id presente")
            elif table == 'folders' and 'parent_folder_id' in column_names:
                print(f"    ✅ Estructura jerárquica configurada")
            elif table == 'files' and 'relative_path' in column_names:
                print(f"    ✅ Metadatos de archivos configurados")
        else:
            print(f"  ❌ {table} - NO ENCONTRADA")
    
    return all(table in tables for table in expected_tables)

if __name__ == "__main__":
    print("🗄️  HTTPFileServer - Migración de Base de Datos Existente")
    print("=" * 60)
    
    if migrate_existing_database():
        if verify_migration():
            print("\n🎉 ¡Migración completada con éxito!")
            print("\n📊 Resumen de cambios:")
            print("  - users.id → users.user_id")
            print("  - Tabla folders creada con jerarquía")
            print("  - Tabla files creada con metadatos")
            print("  - Índices optimizados creados")
        else:
            print("\n⚠️  Migración completada pero faltan algunas tablas.")
    else:
        print("\n💥 La migración falló.")
        sys.exit(1)
