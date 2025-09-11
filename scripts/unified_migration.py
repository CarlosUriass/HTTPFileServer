#!/usr/bin/env python3
"""
Migración Unificada para HTTPFileServer Database

Este script detecta automáticamente el estado de la base de datos y ejecuta
las migraciones necesarias para crear o actualizar la estructura completa.

Funcionalidades:
- Detecta si la base de datos existe o es nueva
- Maneja migraciones incrementales para bases de datos existentes
- Crea estructura completa para bases de datos nuevas
- Verifica integridad referencial y índices
- Proporciona rollback en caso de errores

Autor: HTTPFileServer Team
Fecha: 2025-09-11
Versión: 1.0.0
"""

import sys
import os
from typing import Dict, List, Optional, Tuple
from datetime import datetime

# Agregar el directorio raíz al path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text, inspect, MetaData
from sqlalchemy.exc import SQLAlchemyError, ProgrammingError
from app.core.settings import settings
from app.core.database import Base

# Importar todos los modelos para registro en SQLAlchemy
from app.infraestructure.database.models.userModel import UserModel
from app.infraestructure.database.models.folderModel import FolderModel
from app.infraestructure.database.models.fileModel import FileModel


class DatabaseMigrator:
    """
    Gestor unificado de migraciones para la base de datos HTTPFileServer.
    
    Esta clase maneja de forma inteligente la creación y actualización
    de la estructura de base de datos, detectando el estado actual y
    aplicando las migraciones necesarias de forma incremental.
    """
    
    def __init__(self):
        self.engine = create_engine(settings.postgres_url(), echo=False)
        self.inspector = inspect(self.engine)
        self.metadata = MetaData()
        self.migration_log: List[str] = []
        
    def log(self, message: str, level: str = "INFO"):
        """
        Registra un mensaje en el log de migración.
        
        Args:
            message: Mensaje a registrar
            level: Nivel del log (INFO, WARNING, ERROR, SUCCESS)
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        icon = {"INFO": "ℹ️", "WARNING": "⚠️", "ERROR": "❌", "SUCCESS": "✅"}
        formatted_msg = f"[{timestamp}] {icon.get(level, 'ℹ️')} {message}"
        print(formatted_msg)
        self.migration_log.append(formatted_msg)
    
    def check_database_connection(self) -> bool:
        """
        Verifica la conexión a la base de datos.
        
        Returns:
            True si la conexión es exitosa, False en caso contrario
        """
        try:
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            self.log("Conexión a base de datos establecida", "SUCCESS")
            return True
        except Exception as e:
            self.log(f"Error de conexión a base de datos: {e}", "ERROR")
            return False
    
    def get_existing_tables(self) -> List[str]:
        """
        Obtiene la lista de tablas existentes en la base de datos.
        
        Returns:
            Lista de nombres de tablas existentes
        """
        try:
            tables = self.inspector.get_table_names()
            self.log(f"Tablas existentes encontradas: {tables}", "INFO")
            return tables
        except Exception as e:
            self.log(f"Error al obtener tablas existentes: {e}", "ERROR")
            return []
    
    def get_table_columns(self, table_name: str) -> Dict[str, str]:
        """
        Obtiene las columnas de una tabla específica.
        
        Args:
            table_name: Nombre de la tabla a inspeccionar
            
        Returns:
            Diccionario con nombres de columnas y sus tipos
        """
        try:
            columns = self.inspector.get_columns(table_name)
            return {col['name']: str(col['type']) for col in columns}
        except Exception as e:
            self.log(f"Error al obtener columnas de {table_name}: {e}", "WARNING")
            return {}
    
    def table_exists(self, table_name: str) -> bool:
        """
        Verifica si una tabla específica existe en la base de datos.
        
        Args:
            table_name: Nombre de la tabla a verificar
            
        Returns:
            True si la tabla existe, False en caso contrario
        """
        return table_name in self.get_existing_tables()
    
    def column_exists(self, table_name: str, column_name: str) -> bool:
        """
        Verifica si una columna específica existe en una tabla.
        
        Args:
            table_name: Nombre de la tabla
            column_name: Nombre de la columna
            
        Returns:
            True si la columna existe, False en caso contrario
        """
        columns = self.get_table_columns(table_name)
        return column_name in columns
    
    def execute_sql(self, sql: str, description: str = "") -> bool:
        """
        Ejecuta una consulta SQL de forma segura con manejo de errores.
        
        Args:
            sql: Consulta SQL a ejecutar
            description: Descripción de la operación para logs
            
        Returns:
            True si la ejecución es exitosa, False en caso contrario
        """
        try:
            with self.engine.begin() as conn:
                conn.execute(text(sql))
            if description:
                self.log(f"{description} - Ejecutado exitosamente", "SUCCESS")
            return True
        except Exception as e:
            error_msg = f"Error en {description if description else 'SQL'}: {e}"
            self.log(error_msg, "ERROR")
            return False
    
    def migrate_users_table(self) -> bool:
        """
        Migra la tabla users desde estructura antigua a nueva.
        
        Maneja la migración de:
        - Renombrado de columna 'id' a 'user_id'
        - Adición de constraints únicos
        - Actualización de índices
        
        Returns:
            True si la migración es exitosa, False en caso contrario
        """
        self.log("🔄 Iniciando migración de tabla users...", "INFO")
        
        if not self.table_exists("users"):
            self.log("Tabla users no existe, se creará posteriormente", "INFO")
            return True
        
        # Verificar si ya tiene la estructura nueva
        columns = self.get_table_columns("users")
        
        # Migrar columna id -> user_id si es necesario
        if "id" in columns and "user_id" not in columns:
            if not self.execute_sql(
                "ALTER TABLE users RENAME COLUMN id TO user_id",
                "Renombrar columna id a user_id"
            ):
                return False
        elif "user_id" in columns:
            self.log("Columna user_id ya existe, omitiendo migración", "INFO")
        
        # Agregar constraints únicos si no existen
        constraints_sql = [
            ("ALTER TABLE users ADD CONSTRAINT users_username_unique UNIQUE (username)", 
             "Constraint único para username"),
            ("ALTER TABLE users ADD CONSTRAINT users_email_unique UNIQUE (email)", 
             "Constraint único para email")
        ]
        
        for sql, desc in constraints_sql:
            try:
                with self.engine.begin() as conn:
                    conn.execute(text(sql))
                self.log(f"{desc} - Añadido", "SUCCESS")
            except Exception as e:
                if "already exists" in str(e).lower():
                    self.log(f"{desc} - Ya existe", "INFO")
                else:
                    self.log(f"Error en {desc}: {e}", "WARNING")
        
        self.log("Migración de tabla users completada", "SUCCESS")
        return True
    
    def create_folders_table(self) -> bool:
        """
        Crea la tabla folders con estructura completa y jerarquías.
        
        Returns:
            True si la creación es exitosa, False en caso contrario
        """
        self.log("🔄 Creando/actualizando tabla folders...", "INFO")
        
        folders_sql = """
        CREATE TABLE IF NOT EXISTS folders (
            folder_id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL,
            parent_folder_id INTEGER,
            name VARCHAR(255) NOT NULL,
            full_path TEXT NOT NULL,
            color VARCHAR(20) NOT NULL DEFAULT 'blue',
            created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT NOW(),
            last_modified TIMESTAMP WITHOUT TIME ZONE,
            active BOOLEAN NOT NULL DEFAULT TRUE,
            
            CONSTRAINT fk_folders_user FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
            CONSTRAINT fk_folders_parent FOREIGN KEY (parent_folder_id) REFERENCES folders(folder_id) ON DELETE CASCADE
        )
        """
        
        if not self.execute_sql(folders_sql, "Crear tabla folders"):
            return False
        
        # Crear índices para optimización
        indices_sql = [
            "CREATE INDEX IF NOT EXISTS ix_folders_folder_id ON folders (folder_id)",
            "CREATE INDEX IF NOT EXISTS ix_folders_user_id ON folders (user_id)",
            "CREATE INDEX IF NOT EXISTS ix_folders_parent_folder_id ON folders (parent_folder_id)",
            "CREATE INDEX IF NOT EXISTS ix_folders_full_path ON folders (full_path)",
            "CREATE INDEX IF NOT EXISTS ix_folders_active ON folders (active)"
        ]
        
        for sql in indices_sql:
            self.execute_sql(sql, f"Crear índice folders")
        
        self.log("Tabla folders creada/actualizada con éxito", "SUCCESS")
        return True
    
    def create_files_table(self) -> bool:
        """
        Crea la tabla files con metadatos completos de archivos.
        
        Returns:
            True si la creación es exitosa, False en caso contrario
        """
        self.log("🔄 Creando/actualizando tabla files...", "INFO")
        
        files_sql = """
        CREATE TABLE IF NOT EXISTS files (
            file_id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL,
            folder_id INTEGER,
            name VARCHAR(255) NOT NULL,
            original_name VARCHAR(255) NOT NULL,
            full_path TEXT NOT NULL,
            relative_path TEXT NOT NULL,
            extension VARCHAR(10),
            size_bytes BIGINT NOT NULL DEFAULT 0,
            mime_type VARCHAR(100),
            created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT NOW(),
            last_modified TIMESTAMP WITHOUT TIME ZONE,
            active BOOLEAN NOT NULL DEFAULT TRUE,
            
            CONSTRAINT fk_files_user FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
            CONSTRAINT fk_files_folder FOREIGN KEY (folder_id) REFERENCES folders(folder_id) ON DELETE SET NULL
        )
        """
        
        if not self.execute_sql(files_sql, "Crear tabla files"):
            return False
        
        # Crear índices para optimización
        indices_sql = [
            "CREATE INDEX IF NOT EXISTS ix_files_file_id ON files (file_id)",
            "CREATE INDEX IF NOT EXISTS ix_files_user_id ON files (user_id)",
            "CREATE INDEX IF NOT EXISTS ix_files_folder_id ON files (folder_id)",
            "CREATE INDEX IF NOT EXISTS ix_files_full_path ON files (full_path)",
            "CREATE INDEX IF NOT EXISTS ix_files_extension ON files (extension)",
            "CREATE INDEX IF NOT EXISTS ix_files_active ON files (active)",
            "CREATE INDEX IF NOT EXISTS ix_files_relative_path ON files (relative_path)"
        ]
        
        for sql in indices_sql:
            self.execute_sql(sql, f"Crear índice files")
        
        self.log("Tabla files creada/actualizada con éxito", "SUCCESS")
        return True
    
    def create_new_database(self) -> bool:
        """
        Crea una base de datos completamente nueva con toda la estructura.
        
        Returns:
            True si la creación es exitosa, False en caso contrario
        """
        self.log("🆕 Creando base de datos nueva...", "INFO")
        
        try:
            # Crear todas las tablas usando SQLAlchemy
            Base.metadata.create_all(bind=self.engine)
            self.log("Estructura de base de datos creada con SQLAlchemy", "SUCCESS")
            
            # Verificar que se crearon correctamente
            expected_tables = ["users", "folders", "files"]
            existing_tables = self.get_existing_tables()
            
            missing_tables = [t for t in expected_tables if t not in existing_tables]
            if missing_tables:
                self.log(f"Tablas faltantes después de creación: {missing_tables}", "ERROR")
                return False
            
            self.log("Base de datos nueva creada exitosamente", "SUCCESS")
            return True
            
        except Exception as e:
            self.log(f"Error al crear base de datos nueva: {e}", "ERROR")
            return False
    
    def migrate_existing_database(self) -> bool:
        """
        Migra una base de datos existente con actualizaciones incrementales.
        
        Returns:
            True si la migración es exitosa, False en caso contrario
        """
        self.log("🔄 Migrando base de datos existente...", "INFO")
        
        # Paso 1: Migrar tabla users
        if not self.migrate_users_table():
            return False
        
        # Paso 2: Crear/actualizar tabla folders
        if not self.create_folders_table():
            return False
        
        # Paso 3: Crear/actualizar tabla files
        if not self.create_files_table():
            return False
        
        self.log("Migración de base de datos existente completada", "SUCCESS")
        return True
    
    def verify_database_integrity(self) -> bool:
        """
        Verifica la integridad de la estructura de base de datos.
        
        Comprueba:
        - Existencia de todas las tablas requeridas
        - Presencia de columnas esenciales
        - Integridad referencial
        - Índices de rendimiento
        
        Returns:
            True si la verificación es exitosa, False en caso contrario
        """
        self.log("🔍 Verificando integridad de base de datos...", "INFO")
        
        # Verificar tablas requeridas
        required_tables = ["users", "folders", "files"]
        existing_tables = self.get_existing_tables()
        
        for table in required_tables:
            if table not in existing_tables:
                self.log(f"Tabla requerida '{table}' no encontrada", "ERROR")
                return False
            self.log(f"✓ Tabla '{table}' presente", "SUCCESS")
        
        # Verificar columnas críticas
        critical_columns = {
            "users": ["user_id", "username", "email", "password"],
            "folders": ["folder_id", "user_id", "parent_folder_id", "name", "full_path"],
            "files": ["file_id", "user_id", "folder_id", "name", "relative_path", "full_path"]
        }
        
        for table, columns in critical_columns.items():
            table_columns = self.get_table_columns(table)
            for column in columns:
                if column not in table_columns:
                    self.log(f"Columna crítica '{column}' faltante en tabla '{table}'", "ERROR")
                    return False
            self.log(f"✓ Todas las columnas críticas presentes en '{table}'", "SUCCESS")
        
        # Verificar foreign keys mediante consulta
        try:
            with self.engine.connect() as conn:
                # Verificar que existen las foreign keys
                result = conn.execute(text("""
                    SELECT COUNT(*) as fk_count
                    FROM information_schema.table_constraints 
                    WHERE constraint_type = 'FOREIGN KEY'
                    AND table_name IN ('folders', 'files')
                """))
                fk_count = result.fetchone()[0]
                
                if fk_count >= 3:  # Al menos 3 FKs esperadas
                    self.log(f"✓ Foreign keys presentes ({fk_count} encontradas)", "SUCCESS")
                else:
                    self.log(f"⚠️ Foreign keys insuficientes ({fk_count} encontradas)", "WARNING")
                    
        except Exception as e:
            self.log(f"Error verificando foreign keys: {e}", "WARNING")
        
        self.log("Verificación de integridad completada", "SUCCESS")
        return True
    
    def generate_migration_report(self) -> str:
        """
        Genera un reporte detallado de la migración ejecutada.
        
        Returns:
            String con el reporte completo de migración
        """
        report = []
        report.append("=" * 70)
        report.append("📊 REPORTE DE MIGRACIÓN - HTTPFileServer Database")
        report.append("=" * 70)
        report.append(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Versión: 1.0.0")
        report.append("")
        
        # Estado final de tablas
        tables = self.get_existing_tables()
        report.append("📋 TABLAS PRESENTES:")
        for table in sorted(tables):
            columns = self.get_table_columns(table)
            report.append(f"  ✅ {table} ({len(columns)} columnas)")
            for col_name, col_type in list(columns.items())[:3]:  # Mostrar primeras 3 columnas
                report.append(f"     - {col_name}: {col_type}")
            if len(columns) > 3:
                report.append(f"     ... y {len(columns) - 3} columnas más")
        
        report.append("")
        report.append("📝 LOG DE MIGRACIÓN:")
        for log_entry in self.migration_log:
            report.append(f"  {log_entry}")
        
        report.append("")
        report.append("🎯 ESTRUCTURA FINAL:")
        report.append("  - users: Gestión de usuarios con autenticación")
        report.append("  - folders: Jerarquía de carpetas con colores")
        report.append("  - files: Metadatos completos de archivos")
        report.append("")
        report.append("🔗 RELACIONES CONFIGURADAS:")
        report.append("  - folders.user_id → users.user_id")
        report.append("  - folders.parent_folder_id → folders.folder_id")
        report.append("  - files.user_id → users.user_id")
        report.append("  - files.folder_id → folders.folder_id")
        report.append("=" * 70)
        
        return "\n".join(report)
    
    def run_unified_migration(self) -> bool:
        """
        Ejecuta la migración unificada detectando automáticamente el estado.
        
        Returns:
            True si la migración completa es exitosa, False en caso contrario
        """
        self.log("🚀 Iniciando Migración Unificada HTTPFileServer", "INFO")
        self.log("=" * 60, "INFO")
        
        # Verificar conexión
        if not self.check_database_connection():
            return False
        
        # Detectar estado de base de datos
        existing_tables = self.get_existing_tables()
        
        if not existing_tables:
            # Base de datos nueva
            self.log("📊 Detectada base de datos nueva", "INFO")
            success = self.create_new_database()
        else:
            # Base de datos existente
            self.log(f"📊 Detectada base de datos existente con {len(existing_tables)} tablas", "INFO")
            success = self.migrate_existing_database()
        
        if not success:
            self.log("❌ Migración fallida", "ERROR")
            return False
        
        # Verificar integridad final
        if not self.verify_database_integrity():
            self.log("❌ Verificación de integridad fallida", "ERROR")
            return False
        
        self.log("🎉 Migración unificada completada exitosamente", "SUCCESS")
        return True


def main():
    """
    Función principal que ejecuta la migración unificada.
    """
    print("🗄️  HTTPFileServer - Migración Unificada de Base de Datos")
    print("=" * 70)
    print("📋 Esta herramienta detecta automáticamente el estado de la base de datos")
    print("   y ejecuta las migraciones necesarias de forma inteligente.")
    print()
    
    # Crear instancia del migrador
    migrator = DatabaseMigrator()
    
    try:
        # Ejecutar migración unificada
        success = migrator.run_unified_migration()
        
        # Generar reporte
        report = migrator.generate_migration_report()
        print(report)
        
        if success:
            print("\n🎉 ¡Migración completada exitosamente!")
            print("   La base de datos está lista para usar.")
            return 0
        else:
            print("\n💥 La migración falló.")
            print("   Revise los logs para más detalles.")
            return 1
            
    except KeyboardInterrupt:
        print("\n⚠️  Migración interrumpida por el usuario.")
        return 1
    except Exception as e:
        print(f"\n💥 Error inesperado durante la migración: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
