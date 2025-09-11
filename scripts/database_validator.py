#!/usr/bin/env python3
"""
Herramientas de Validación y Rollback para HTTPFileServer Database

Este script proporciona utilidades para validar el estado de la base de datos
y realizar rollbacks seguros en caso de problemas con las migraciones.

Funcionalidades:
- Validación completa de integridad de datos
- Backup de estructuras antes de migraciones
- Rollback seguro a estados anteriores
- Diagnóstico de problemas de rendimiento
- Reparación automática de inconsistencias menores

Autor: HTTPFileServer Team
Fecha: 2025-09-11
Versión: 1.0.0
"""

import sys
import os
import json
from typing import Dict, List, Optional, Any
from datetime import datetime
import subprocess

# Agregar el directorio raíz al path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text, inspect
from app.core.settings import settings


class DatabaseValidator:
    """
    Validador de integridad y herramientas de rollback para la base de datos.
    
    Esta clase proporciona funcionalidades avanzadas para validar el estado
    de la base de datos, crear backups de estructura y realizar rollbacks
    seguros cuando sea necesario.
    """
    
    def __init__(self):
        self.engine = create_engine(settings.postgres_url(), echo=False)
        self.inspector = inspect(self.engine)
        
    def log(self, message: str, level: str = "INFO"):
        """
        Registra un mensaje con timestamp y nivel.
        
        Args:
            message: Mensaje a registrar
            level: Nivel del log (INFO, WARNING, ERROR, SUCCESS)
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        icon = {"INFO": "ℹ️", "WARNING": "⚠️", "ERROR": "❌", "SUCCESS": "✅"}
        print(f"[{timestamp}] {icon.get(level, 'ℹ️')} {message}")
    
    def validate_table_structure(self) -> Dict[str, Any]:
        """
        Valida la estructura completa de todas las tablas.
        
        Returns:
            Diccionario con el resultado de la validación
        """
        self.log("🔍 Validando estructura de tablas...", "INFO")
        
        validation_result = {
            "valid": True,
            "tables": {},
            "errors": [],
            "warnings": []
        }
        
        expected_structure = {
            "users": {
                "required_columns": ["user_id", "username", "email", "password", "created_at"],
                "primary_key": "user_id",
                "unique_constraints": ["username", "email"]
            },
            "folders": {
                "required_columns": ["folder_id", "user_id", "parent_folder_id", "name", "full_path", "color", "active"],
                "primary_key": "folder_id",
                "foreign_keys": {"user_id": "users.user_id", "parent_folder_id": "folders.folder_id"}
            },
            "files": {
                "required_columns": ["file_id", "user_id", "folder_id", "name", "original_name", "full_path", "relative_path", "active"],
                "primary_key": "file_id",
                "foreign_keys": {"user_id": "users.user_id", "folder_id": "folders.folder_id"}
            }
        }
        
        existing_tables = self.inspector.get_table_names()
        
        for table_name, expected in expected_structure.items():
            table_validation = {"exists": False, "columns": {}, "issues": []}
            
            if table_name not in existing_tables:
                table_validation["issues"].append(f"Tabla '{table_name}' no existe")
                validation_result["errors"].append(f"Tabla faltante: {table_name}")
                validation_result["valid"] = False
            else:
                table_validation["exists"] = True
                
                # Validar columnas
                columns = {col['name']: col for col in self.inspector.get_columns(table_name)}
                
                for req_col in expected["required_columns"]:
                    if req_col in columns:
                        table_validation["columns"][req_col] = "presente"
                    else:
                        table_validation["columns"][req_col] = "faltante"
                        table_validation["issues"].append(f"Columna faltante: {req_col}")
                        validation_result["errors"].append(f"{table_name}.{req_col} faltante")
                        validation_result["valid"] = False
                
                # Validar primary key
                pk_constraint = self.inspector.get_pk_constraint(table_name)
                if expected["primary_key"] not in pk_constraint.get("constrained_columns", []):
                    table_validation["issues"].append(f"Primary key incorrecta: esperada {expected['primary_key']}")
                    validation_result["warnings"].append(f"Primary key de {table_name} puede estar mal configurada")
            
            validation_result["tables"][table_name] = table_validation
        
        if validation_result["valid"]:
            self.log("✅ Estructura de tablas válida", "SUCCESS")
        else:
            self.log(f"❌ Estructura de tablas inválida: {len(validation_result['errors'])} errores", "ERROR")
        
        return validation_result
    
    def validate_data_integrity(self) -> Dict[str, Any]:
        """
        Valida la integridad referencial y consistencia de datos.
        
        Returns:
            Diccionario con el resultado de la validación de datos
        """
        self.log("🔍 Validando integridad de datos...", "INFO")
        
        integrity_result = {
            "valid": True,
            "checks": {},
            "errors": [],
            "stats": {}
        }
        
        try:
            with self.engine.connect() as conn:
                # Check 1: Usuarios sin carpetas huérfanas
                result = conn.execute(text("""
                    SELECT COUNT(*) as orphaned_folders
                    FROM folders f
                    LEFT JOIN users u ON f.user_id = u.user_id
                    WHERE u.user_id IS NULL
                """))
                orphaned_folders = result.fetchone()[0]
                
                integrity_result["checks"]["orphaned_folders"] = orphaned_folders
                if orphaned_folders > 0:
                    integrity_result["errors"].append(f"{orphaned_folders} carpetas huérfanas encontradas")
                    integrity_result["valid"] = False
                
                # Check 2: Archivos sin usuarios huérfanos
                result = conn.execute(text("""
                    SELECT COUNT(*) as orphaned_files
                    FROM files f
                    LEFT JOIN users u ON f.user_id = u.user_id
                    WHERE u.user_id IS NULL
                """))
                orphaned_files = result.fetchone()[0]
                
                integrity_result["checks"]["orphaned_files"] = orphaned_files
                if orphaned_files > 0:
                    integrity_result["errors"].append(f"{orphaned_files} archivos huérfanos encontrados")
                    integrity_result["valid"] = False
                
                # Check 3: Carpetas con referencias circulares
                result = conn.execute(text("""
                    WITH RECURSIVE folder_hierarchy AS (
                        SELECT folder_id, parent_folder_id, name, 1 as level, ARRAY[folder_id] as path
                        FROM folders WHERE parent_folder_id IS NULL
                        
                        UNION ALL
                        
                        SELECT f.folder_id, f.parent_folder_id, f.name, fh.level + 1, fh.path || f.folder_id
                        FROM folders f
                        JOIN folder_hierarchy fh ON f.parent_folder_id = fh.folder_id
                        WHERE NOT f.folder_id = ANY(fh.path) AND fh.level < 20
                    )
                    SELECT COUNT(*) as total_in_hierarchy FROM folder_hierarchy
                """))
                hierarchy_count = result.fetchone()[0]
                
                result = conn.execute(text("SELECT COUNT(*) as total_folders FROM folders"))
                total_folders = result.fetchone()[0]
                
                if total_folders > 0 and hierarchy_count < total_folders:
                    circular_refs = total_folders - hierarchy_count
                    integrity_result["errors"].append(f"Posibles {circular_refs} referencias circulares en carpetas")
                    integrity_result["valid"] = False
                
                # Stats generales
                result = conn.execute(text("SELECT COUNT(*) as user_count FROM users"))
                integrity_result["stats"]["users"] = result.fetchone()[0]
                
                result = conn.execute(text("SELECT COUNT(*) as folder_count FROM folders WHERE active = true"))
                integrity_result["stats"]["active_folders"] = result.fetchone()[0]
                
                result = conn.execute(text("SELECT COUNT(*) as file_count FROM files WHERE active = true"))
                integrity_result["stats"]["active_files"] = result.fetchone()[0]
                
        except Exception as e:
            integrity_result["errors"].append(f"Error en validación de integridad: {e}")
            integrity_result["valid"] = False
        
        if integrity_result["valid"]:
            self.log("✅ Integridad de datos válida", "SUCCESS")
        else:
            self.log(f"❌ Problemas de integridad: {len(integrity_result['errors'])} errores", "ERROR")
        
        return integrity_result
    
    def create_structure_backup(self) -> Optional[str]:
        """
        Crea un backup de la estructura de la base de datos.
        
        Returns:
            Ruta del archivo de backup creado o None si falla
        """
        self.log("💾 Creando backup de estructura...", "INFO")
        
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_filename = f"httppfileserver_structure_backup_{timestamp}.sql"
            backup_path = os.path.join(os.path.dirname(__file__), "backups", backup_filename)
            
            # Crear directorio de backups si no existe
            os.makedirs(os.path.dirname(backup_path), exist_ok=True)
            
            # Ejecutar pg_dump para estructura solamente
            db_url = settings.postgres_url()
            # Extraer componentes de la URL
            from urllib.parse import urlparse
            parsed = urlparse(db_url)
            
            cmd = [
                "pg_dump",
                "--schema-only",  # Solo estructura
                "--no-owner",
                "--no-privileges",
                "-h", parsed.hostname,
                "-p", str(parsed.port or 5432),
                "-U", parsed.username,
                "-d", parsed.path.lstrip('/'),
                "-f", backup_path
            ]
            
            # Configurar variable de entorno para contraseña
            env = os.environ.copy()
            env["PGPASSWORD"] = parsed.password
            
            result = subprocess.run(cmd, env=env, capture_output=True, text=True)
            
            if result.returncode == 0:
                self.log(f"✅ Backup creado: {backup_filename}", "SUCCESS")
                return backup_path
            else:
                self.log(f"❌ Error en backup: {result.stderr}", "ERROR")
                return None
                
        except Exception as e:
            self.log(f"❌ Error al crear backup: {e}", "ERROR")
            return None
    
    def analyze_performance(self) -> Dict[str, Any]:
        """
        Analiza el rendimiento de la base de datos y sugiere optimizaciones.
        
        Returns:
            Diccionario con análisis de rendimiento
        """
        self.log("🔍 Analizando rendimiento...", "INFO")
        
        performance_result = {
            "indexes": {},
            "suggestions": [],
            "stats": {}
        }
        
        try:
            with self.engine.connect() as conn:
                # Verificar índices existentes
                for table in ["users", "folders", "files"]:
                    result = conn.execute(text(f"""
                        SELECT indexname, indexdef
                        FROM pg_indexes
                        WHERE tablename = '{table}'
                    """))
                    
                    indexes = [{"name": row[0], "definition": row[1]} for row in result]
                    performance_result["indexes"][table] = indexes
                
                # Sugerir índices faltantes basado en consultas comunes
                expected_indexes = {
                    "folders": ["user_id", "parent_folder_id", "full_path", "active"],
                    "files": ["user_id", "folder_id", "extension", "active", "relative_path"]
                }
                
                for table, expected_cols in expected_indexes.items():
                    existing_index_names = [idx["name"] for idx in performance_result["indexes"].get(table, [])]
                    
                    for col in expected_cols:
                        index_name = f"ix_{table}_{col}"
                        if not any(index_name in name for name in existing_index_names):
                            performance_result["suggestions"].append(
                                f"Considerar índice en {table}.{col} para mejorar consultas"
                            )
                
                # Estadísticas de tablas
                for table in ["users", "folders", "files"]:
                    result = conn.execute(text(f"""
                        SELECT 
                            relname as table_name,
                            n_tup_ins as inserts,
                            n_tup_upd as updates,
                            n_tup_del as deletes,
                            n_live_tup as live_tuples,
                            n_dead_tup as dead_tuples
                        FROM pg_stat_user_tables
                        WHERE relname = '{table}'
                    """))
                    
                    row = result.fetchone()
                    if row:
                        performance_result["stats"][table] = {
                            "inserts": row[1],
                            "updates": row[2],
                            "deletes": row[3],
                            "live_tuples": row[4],
                            "dead_tuples": row[5]
                        }
                        
                        # Sugerir VACUUM si hay muchas tuplas muertas
                        if row[5] > row[4] * 0.2:  # Más del 20% de tuplas muertas
                            performance_result["suggestions"].append(
                                f"Ejecutar VACUUM en tabla {table} (muchas tuplas muertas)"
                            )
                
        except Exception as e:
            self.log(f"⚠️ Error en análisis de rendimiento: {e}", "WARNING")
        
        self.log(f"📊 Análisis completado: {len(performance_result['suggestions'])} sugerencias", "INFO")
        return performance_result
    
    def repair_minor_issues(self) -> bool:
        """
        Repara automáticamente problemas menores de integridad.
        
        Returns:
            True si las reparaciones son exitosas, False en caso contrario
        """
        self.log("🔧 Iniciando reparación automática...", "INFO")
        
        repairs_made = 0
        
        try:
            with self.engine.begin() as conn:
                # Reparación 1: Actualizar timestamps faltantes
                result = conn.execute(text("""
                    UPDATE folders 
                    SET last_modified = created_at 
                    WHERE last_modified IS NULL
                """))
                if result.rowcount > 0:
                    self.log(f"✅ Actualizados {result.rowcount} timestamps en folders", "SUCCESS")
                    repairs_made += result.rowcount
                
                result = conn.execute(text("""
                    UPDATE files 
                    SET last_modified = created_at 
                    WHERE last_modified IS NULL
                """))
                if result.rowcount > 0:
                    self.log(f"✅ Actualizados {result.rowcount} timestamps en files", "SUCCESS")
                    repairs_made += result.rowcount
                
                # Reparación 2: Limpiar rutas duplicadas o inconsistentes
                result = conn.execute(text("""
                    UPDATE folders 
                    SET full_path = TRIM(full_path)
                    WHERE full_path != TRIM(full_path)
                """))
                if result.rowcount > 0:
                    self.log(f"✅ Limpiadas {result.rowcount} rutas en folders", "SUCCESS")
                    repairs_made += result.rowcount
                
                # Reparación 3: Normalizar extensiones de archivos
                result = conn.execute(text("""
                    UPDATE files 
                    SET extension = LOWER(TRIM(extension))
                    WHERE extension IS NOT NULL 
                    AND extension != LOWER(TRIM(extension))
                """))
                if result.rowcount > 0:
                    self.log(f"✅ Normalizadas {result.rowcount} extensiones", "SUCCESS")
                    repairs_made += result.rowcount
                
        except Exception as e:
            self.log(f"❌ Error durante reparación: {e}", "ERROR")
            return False
        
        if repairs_made > 0:
            self.log(f"🔧 Reparación completada: {repairs_made} elementos corregidos", "SUCCESS")
        else:
            self.log("ℹ️ No se encontraron problemas menores que reparar", "INFO")
        
        return True
    
    def generate_validation_report(self) -> str:
        """
        Genera un reporte completo de validación.
        
        Returns:
            String con el reporte completo
        """
        self.log("📋 Generando reporte de validación...", "INFO")
        
        # Ejecutar todas las validaciones
        structure_validation = self.validate_table_structure()
        integrity_validation = self.validate_data_integrity()
        performance_analysis = self.analyze_performance()
        
        report = []
        report.append("=" * 70)
        report.append("📊 REPORTE DE VALIDACIÓN - HTTPFileServer Database")
        report.append("=" * 70)
        report.append(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        # Resumen ejecutivo
        total_errors = len(structure_validation["errors"]) + len(integrity_validation["errors"])
        total_warnings = len(structure_validation["warnings"])
        
        if total_errors == 0:
            report.append("🎉 ESTADO: SALUDABLE")
        elif total_errors < 5:
            report.append("⚠️ ESTADO: NECESITA ATENCIÓN")
        else:
            report.append("❌ ESTADO: CRÍTICO")
        
        report.append(f"   - Errores: {total_errors}")
        report.append(f"   - Advertencias: {total_warnings}")
        report.append("")
        
        # Estructura de tablas
        report.append("📋 ESTRUCTURA DE TABLAS:")
        for table, validation in structure_validation["tables"].items():
            status = "✅" if validation["exists"] and not validation["issues"] else "❌"
            report.append(f"  {status} {table}")
            if validation["issues"]:
                for issue in validation["issues"]:
                    report.append(f"     - {issue}")
        
        report.append("")
        
        # Integridad de datos
        report.append("🔗 INTEGRIDAD DE DATOS:")
        if integrity_validation["valid"]:
            report.append("  ✅ Integridad referencial válida")
        else:
            for error in integrity_validation["errors"]:
                report.append(f"  ❌ {error}")
        
        # Estadísticas
        if integrity_validation["stats"]:
            report.append("")
            report.append("📊 ESTADÍSTICAS:")
            for key, value in integrity_validation["stats"].items():
                report.append(f"  - {key}: {value}")
        
        # Sugerencias de rendimiento
        if performance_analysis["suggestions"]:
            report.append("")
            report.append("🚀 SUGERENCIAS DE RENDIMIENTO:")
            for suggestion in performance_analysis["suggestions"]:
                report.append(f"  💡 {suggestion}")
        
        report.append("")
        report.append("=" * 70)
        
        return "\n".join(report)


def main():
    """
    Función principal para ejecutar validaciones y diagnósticos.
    """
    import argparse
    
    parser = argparse.ArgumentParser(description="Herramientas de validación para HTTPFileServer DB")
    parser.add_argument("--validate", action="store_true", help="Ejecutar validación completa")
    parser.add_argument("--backup", action="store_true", help="Crear backup de estructura")
    parser.add_argument("--repair", action="store_true", help="Reparar problemas menores")
    parser.add_argument("--report", action="store_true", help="Generar reporte detallado")
    
    args = parser.parse_args()
    
    if not any(vars(args).values()):
        # Si no se especifican argumentos, ejecutar validación básica
        args.validate = True
        args.report = True
    
    print("🔧 HTTPFileServer - Herramientas de Validación y Diagnóstico")
    print("=" * 70)
    
    validator = DatabaseValidator()
    
    try:
        if args.backup:
            backup_path = validator.create_structure_backup()
            if backup_path:
                print(f"💾 Backup creado en: {backup_path}")
        
        if args.repair:
            validator.repair_minor_issues()
        
        if args.validate:
            structure_result = validator.validate_table_structure()
            integrity_result = validator.validate_data_integrity()
            
            if structure_result["valid"] and integrity_result["valid"]:
                print("\n🎉 Base de datos validada correctamente")
            else:
                print("\n⚠️ Se encontraron problemas en la validación")
        
        if args.report:
            report = validator.generate_validation_report()
            print("\n" + report)
            
            # Guardar reporte en archivo
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_filename = f"validation_report_{timestamp}.txt"
            with open(report_filename, 'w', encoding='utf-8') as f:
                f.write(report)
            print(f"\n📄 Reporte guardado en: {report_filename}")
        
        return 0
        
    except Exception as e:
        print(f"\n💥 Error durante la validación: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
