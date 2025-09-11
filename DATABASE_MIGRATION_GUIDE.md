# 🗄️ HTTPFileServer - Guía de Migración de Base de Datos

Esta guía proporciona información completa sobre el sistema de migración unificado de HTTPFileServer, incluyendo instalación, configuración, ejecución y resolución de problemas.

## 📋 Índice

1. [Descripción General](#descripción-general)
2. [Requisitos Previos](#requisitos-previos)
3. [Arquitectura de la Base de Datos](#arquitectura-de-la-base-de-datos)
4. [Herramientas de Migración](#herramientas-de-migración)
5. [Guía de Instalación](#guía-de-instalación)
6. [Resolución de Problemas](#resolución-de-problemas)
7. [Mantenimiento](#mantenimiento)

## 🎯 Descripción General

El sistema de migración de HTTPFileServer está diseñado para ser **inteligente y adaptativo**, detectando automáticamente el estado de la base de datos y aplicando las migraciones necesarias. Soporta tanto instalaciones completamente nuevas como actualizaciones de bases de datos existentes.

### Características Principales

- **🔍 Detección Automática**: Identifica si la BD es nueva o existente
- **📊 Migración Incremental**: Aplica solo los cambios necesarios
- **🛡️ Rollback Seguro**: Permite reversión en caso de errores
- **✅ Validación Completa**: Verifica integridad antes y después
- **📈 Optimización**: Crea índices para rendimiento óptimo
- **📋 Reportes Detallados**: Logs completos de todas las operaciones

## ⚙️ Requisitos Previos

### Software Necesario

```bash
# PostgreSQL 12+ (recomendado 14+)
postgresql-server >= 12.0

# Python 3.8+ con dependencias
python >= 3.8
sqlalchemy >= 1.4.0
psycopg2-binary >= 2.9.0

# Herramientas adicionales (opcionales)
pg_dump  # Para backups automáticos
```

### Variables de Entorno

Configura las siguientes variables en tu archivo `.env` o sistema:

```bash
# Configuración de Base de Datos
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=httpfileserver
POSTGRES_USER=tu_usuario
POSTGRES_PASSWORD=tu_password

# URL completa (alternativa)
DATABASE_URL=postgresql://usuario:password@localhost:5432/httpfileserver
```

## 🏗️ Arquitectura de la Base de Datos

### Diagrama de Relaciones

```
┌─────────────┐    1:N    ┌─────────────┐    1:N    ┌─────────────┐
│    USERS    │ ────────► │   FOLDERS   │ ────────► │    FILES    │
└─────────────┘           └─────────────┘           └─────────────┘
│                         │                         │
├─ user_id (PK)           ├─ folder_id (PK)         ├─ file_id (PK)
├─ username (UNIQUE)      ├─ user_id (FK)           ├─ user_id (FK)
├─ email (UNIQUE)         ├─ parent_folder_id (FK)  ├─ folder_id (FK)
├─ password               ├─ name                    ├─ name
├─ last_login             ├─ full_path              ├─ original_name
└─ created_at             ├─ color                  ├─ full_path
                          ├─ created_at             ├─ relative_path
                          ├─ last_modified          ├─ extension
                          └─ active                 ├─ size_bytes
                                                    ├─ mime_type
                           ┌─────────────┐          ├─ created_at
                           │   FOLDERS   │          ├─ last_modified
                           │ (SELF REF)  │          └─ active
                           └─────────────┘
```

### Descripción de Tablas

#### 👤 USERS

Almacena información de usuarios del sistema con autenticación.

| Campo        | Tipo                | Descripción                      |
| ------------ | ------------------- | -------------------------------- |
| `user_id`    | SERIAL PK           | Identificador único del usuario  |
| `username`   | VARCHAR(255) UNIQUE | Nombre de usuario único          |
| `email`      | VARCHAR(255) UNIQUE | Email único del usuario          |
| `password`   | VARCHAR             | Contraseña encriptada con bcrypt |
| `last_login` | TIMESTAMP           | Última fecha de acceso           |
| `created_at` | TIMESTAMP           | Fecha de registro                |

#### 📁 FOLDERS

Gestiona la jerarquía de carpetas con estructura de árbol.

| Campo              | Tipo         | Descripción                       |
| ------------------ | ------------ | --------------------------------- |
| `folder_id`        | SERIAL PK    | Identificador único de la carpeta |
| `user_id`          | INTEGER FK   | Referencia al usuario propietario |
| `parent_folder_id` | INTEGER FK   | Carpeta padre (NULL = raíz)       |
| `name`             | VARCHAR(255) | Nombre de la carpeta              |
| `full_path`        | TEXT         | Ruta completa para búsquedas      |
| `color`            | VARCHAR(20)  | Color para la interfaz            |
| `created_at`       | TIMESTAMP    | Fecha de creación                 |
| `last_modified`    | TIMESTAMP    | Última modificación               |
| `active`           | BOOLEAN      | Estado activo (soft delete)       |

#### 📄 FILES

Almacena metadatos completos de archivos.

| Campo           | Tipo         | Descripción                       |
| --------------- | ------------ | --------------------------------- |
| `file_id`       | SERIAL PK    | Identificador único del archivo   |
| `user_id`       | INTEGER FK   | Referencia al usuario propietario |
| `folder_id`     | INTEGER FK   | Carpeta contenedora (NULL = raíz) |
| `name`          | VARCHAR(255) | Nombre final del archivo          |
| `original_name` | VARCHAR(255) | Nombre original al subir          |
| `full_path`     | TEXT         | Ruta completa en el servidor      |
| `relative_path` | TEXT         | Ruta relativa del usuario         |
| `extension`     | VARCHAR(10)  | Extensión del archivo             |
| `size_bytes`    | BIGINT       | Tamaño en bytes                   |
| `mime_type`     | VARCHAR(100) | Tipo MIME del archivo             |
| `created_at`    | TIMESTAMP    | Fecha de subida                   |
| `last_modified` | TIMESTAMP    | Última modificación               |
| `active`        | BOOLEAN      | Estado activo (soft delete)       |

## 🛠️ Herramientas de Migración

### 1. Migración Unificada (`unified_migration.py`)

**Propósito**: Script principal que detecta automáticamente el estado de la BD y ejecuta las migraciones necesarias.

```bash
# Ejecutar migración automática
python scripts/unified_migration.py
```

**Funcionalidades**:

- ✅ Detección automática de BD nueva vs existente
- ✅ Migración incremental de esquemas existentes
- ✅ Creación completa para BD nuevas
- ✅ Verificación de integridad post-migración
- ✅ Rollback automático en caso de errores
- ✅ Logs detallados con timestamps

### 2. Validador de Base de Datos (`database_validator.py`)

**Propósito**: Herramientas avanzadas de validación, diagnóstico y reparación.

```bash
# Validación completa con reporte
python scripts/database_validator.py --validate --report

# Crear backup de estructura
python scripts/database_validator.py --backup

# Reparar problemas menores
python scripts/database_validator.py --repair

# Todas las opciones
python scripts/database_validator.py --validate --backup --repair --report
```

**Funcionalidades**:

- ✅ Validación de estructura de tablas
- ✅ Verificación de integridad referencial
- ✅ Análisis de rendimiento con sugerencias
- ✅ Backup automático de estructura
- ✅ Reparación automática de problemas menores
- ✅ Reportes detallados con métricas

## 📥 Guía de Instalación

### Instalación Paso a Paso

#### 1. Preparación del Entorno

```bash
# Clonar el repositorio
git clone https://github.com/CarlosUriass/HTTPFileServer.git
cd HTTPFileServer

# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Instalar dependencias
pip install -r requirements.txt
```

#### 2. Configuración de Base de Datos

```bash
# Crear base de datos PostgreSQL
createdb httpfileserver

# Configurar variables de entorno
cp .env.example .env
# Editar .env con tus credenciales de BD
```

#### 3. Ejecutar Migración

```bash
# Opción 1: Migración automática (RECOMENDADA)
python scripts/unified_migration.py

# Opción 2: Validación previa + migración
python scripts/database_validator.py --validate
python scripts/unified_migration.py
```

#### 4. Verificación Post-Instalación

```bash
# Validar instalación completa
python scripts/database_validator.py --validate --report

# Ejecutar tests (si están disponibles)
python -m pytest tests/

# Iniciar servidor para verificar
python main.py
```

### Salida Esperada

Una migración exitosa debe mostrar:

```
🗄️  HTTPFileServer - Migración Unificada de Base de Datos
======================================================================
📋 Esta herramienta detecta automáticamente el estado de la base de datos
   y ejecuta las migraciones necesarias de forma inteligente.

[12:34:56] ✅ Conexión a base de datos establecida
[12:34:56] ℹ️ Detectada base de datos nueva
[12:34:57] ✅ Estructura de base de datos creada con SQLAlchemy
[12:34:57] ✅ Base de datos nueva creada exitosamente
[12:34:58] ✅ Tabla 'users' presente
[12:34:58] ✅ Tabla 'folders' presente
[12:34:58] ✅ Tabla 'files' presente
[12:34:58] ✅ Todas las columnas críticas presentes en 'users'
[12:34:58] ✅ Todas las columnas críticas presentes en 'folders'
[12:34:58] ✅ Todas las columnas críticas presentes en 'files'
[12:34:58] ✅ Foreign keys presentes (3 encontradas)
[12:34:58] ✅ Verificación de integridad completada
[12:34:58] ✅ Migración unificada completada exitosamente

======================================================================
📊 REPORTE DE MIGRACIÓN - HTTPFileServer Database
======================================================================
Fecha: 2025-09-11 12:34:58
Versión: 1.0.0

🎉 ¡Migración completada exitosamente!
   La base de datos está lista para usar.
```

## 🔧 Resolución de Problemas

### Problemas Comunes

#### Error: "connection refused"

```bash
# Verificar que PostgreSQL esté ejecutándose
sudo systemctl status postgresql  # Linux
brew services list | grep postgres  # Mac

# Iniciar PostgreSQL si es necesario
sudo systemctl start postgresql  # Linux
brew services start postgresql  # Mac
```

#### Error: "database does not exist"

```bash
# Crear la base de datos
createdb httpfileserver

# O usando psql
psql -U postgres
CREATE DATABASE httpfileserver;
```

#### Error: "permission denied"

```bash
# Verificar permisos del usuario
psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE httpfileserver TO tu_usuario;"
```

#### Error: "table already exists"

```bash
# Ejecutar validación para diagnóstico
python scripts/database_validator.py --validate

# Si hay problemas, crear backup y limpiar
python scripts/database_validator.py --backup
# Luego eliminar tablas problemáticas manualmente
```

### Logs de Diagnóstico

Los scripts generan logs detallados que puedes revisar:

```bash
# Habilitar logs verbosos
export SQLALCHEMY_ECHO=true
python scripts/unified_migration.py

# Generar reporte de diagnóstico
python scripts/database_validator.py --report
```

### Rollback Manual

Si necesitas revertir cambios:

```bash
# 1. Crear backup antes de cualquier cambio
python scripts/database_validator.py --backup

# 2. En caso de problemas, restaurar desde backup
pg_restore -d httpfileserver backup_file.sql

# 3. O eliminar y recrear BD
dropdb httpfileserver
createdb httpfileserver
python scripts/unified_migration.py
```

## 🔄 Mantenimiento

### Tareas de Mantenimiento Regular

#### Validación Semanal

```bash
# Ejecutar cada semana
python scripts/database_validator.py --validate --repair --report
```

#### Backup Mensual

```bash
# Backup de estructura y datos
python scripts/database_validator.py --backup

# Backup completo con datos
pg_dump httpfileserver > backup_completo_$(date +%Y%m%d).sql
```

#### Optimización Trimestral

```bash
# Analizar rendimiento
python scripts/database_validator.py --report

# VACUUM y ANALYZE manual si es necesario
psql httpfileserver -c "VACUUM ANALYZE;"
```

### Monitoreo de Salud

#### Métricas Importantes

```sql
-- Tamaño de tablas
SELECT
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;

-- Estadísticas de actividad
SELECT
    relname,
    n_tup_ins as inserts,
    n_tup_upd as updates,
    n_tup_del as deletes,
    n_live_tup as live_tuples,
    n_dead_tup as dead_tuples
FROM pg_stat_user_tables;

-- Uso de índices
SELECT
    indexrelname,
    idx_tup_read,
    idx_tup_fetch
FROM pg_stat_user_indexes
ORDER BY idx_tup_read DESC;
```

### Actualizaciones de Esquema

Para futuras actualizaciones:

1. **Crear migración nueva** en `scripts/migrations/`
2. **Actualizar modelos** SQLAlchemy
3. **Ejecutar validación** previa
4. **Aplicar migración** con backup
5. **Verificar integridad** post-migración

```bash
# Proceso recomendado para actualizaciones
python scripts/database_validator.py --backup
python scripts/unified_migration.py
python scripts/database_validator.py --validate --report
```

**💡 Tip**: Siempre ejecuta `database_validator.py --backup` antes de hacer cambios importantes en producción.

**⚠️ Advertencia**: Los scripts de migración están diseñados para ser idempotentes, pero siempre haz backups en entornos de producción.
