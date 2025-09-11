# 📁 Sistema de Gestión de Archivos y Carpetas con Base de Datos

## 🏗️ Diseño de Base de Datos

### Estructura Jerárquica (Adjacency List Pattern)

#### Tabla `folders`

```sql
- folder_id (PK, auto-increment)
- user_id (FK -> users.user_id)
- parent_folder_id (FK -> folders.folder_id, nullable)
- name (varchar 255)
- full_path (text, indexado) - Ruta completa para búsquedas rápidas
- color (varchar 20, default 'blue')
- created_at (datetime)
- last_modified (datetime, nullable)
- active (boolean, default true) - Para soft delete
```

#### Tabla `files`

```sql
- file_id (PK, auto-increment)
- user_id (FK -> users.user_id)
- folder_id (FK -> folders.folder_id, nullable) - NULL si está en raíz
- name (varchar 255) - Nombre actual
- original_name (varchar 255) - Nombre original al subir
- full_path (text, indexado) - Ruta completa en sistema de archivos
- relative_path (text) - Ruta relativa desde directorio del usuario
- extension (varchar 10, indexado)
- size_bytes (bigint)
- mime_type (varchar 100, nullable)
- created_at (datetime)
- last_modified (datetime, nullable)
- active (boolean, default true) - Para soft delete
```

#### Tabla `users` (actualizada)

```sql
- user_id (PK, auto-increment) - Cambiado de 'id' a 'user_id'
- username (varchar 255, unique, indexado)
- email (varchar 255, unique, indexado)
- password (varchar)
- last_login (datetime, nullable)
- created_at (datetime)
```

## 🔄 Relaciones SQLAlchemy

### FolderModel

```python
# Self-referencing para jerarquía
parent = relationship("FolderModel", remote_side=[folder_id], back_populates="children")
children = relationship("FolderModel", back_populates="parent", cascade="all, delete-orphan")

# Relación con usuario y archivos
user = relationship("UserModel", back_populates="folders")
files = relationship("FileModel", back_populates="folder", cascade="all, delete-orphan")
```

### FileModel

```python
folder = relationship("FolderModel", back_populates="files")
user = relationship("UserModel", back_populates="files")
```

### UserModel

```python
folders = relationship("FolderModel", back_populates="user", cascade="all, delete-orphan")
files = relationship("FileModel", back_populates="user", cascade="all, delete-orphan")
```

## 🏪 Repositorios Implementados

### FolderRepository

- ✅ `create_folder()` - Crea carpeta con ruta automática
- ✅ `get_folder_by_path()` - Búsqueda por ruta completa
- ✅ `get_folders_by_parent()` - Lista hijos de una carpeta
- ✅ `rename_folder()` - Renombra y actualiza rutas recursivamente
- ✅ `delete_folder()` - Soft delete recursivo
- ✅ `ensure_folder_path()` - Crea estructura completa si no existe
- ✅ `get_user_folders_tree()` - Árbol completo de carpetas

### FileRepository

- ✅ `create_file()` - Registra archivo con metadatos
- ✅ `get_file_by_path()` - Búsqueda por ruta relativa
- ✅ `get_files_by_folder()` - Lista archivos de una carpeta
- ✅ `rename_file()` - Renombra archivo y actualiza metadatos
- ✅ `delete_file()` - Soft delete
- ✅ `move_file_to_folder()` - Mueve archivo entre carpetas
- ✅ `get_user_storage_stats()` - Estadísticas de uso
- ✅ `search_files()` - Búsqueda por nombre

### UserRepository (actualizado)

- ✅ `get_user_by_username()` - Compatible con FileService
- ✅ `get_user_by_id()` - Búsqueda por ID

## 🛠️ Servicios Integrados

### FileService (actualizado)

Ahora integra completamente con la base de datos:

#### `upload_file_with_path()`

1. Valida usuario en BD
2. Limpia y valida ruta
3. Crea estructura de carpetas en BD (`ensure_folder_path`)
4. Guarda archivo físicamente
5. Registra archivo en BD con metadatos

#### `rename_file()`

1. Actualiza BD (`file_repo.rename_file()`)
2. Renombra archivo físico
3. Mantiene sincronización BD ↔ Sistema de archivos

#### `remove_file()`

1. Soft delete en BD (`active = false`)
2. Elimina archivo físico

#### Métodos de carpetas actualizados

- `create_folder()` - Registra en BD
- `rename_folder()` - Actualiza BD recursivamente
- `delete_folder()` - Soft delete recursivo

## 🚀 Endpoints Disponibles

### Archivos

- `POST /upload-with-path` - Subida con estructura completa
- `PATCH /rename` - Renombrar archivo ✨ NUEVO
- `POST /delete` - Eliminar archivo
- `GET /structure` - Ver estructura jerárquica

### Carpetas

- `POST /folders/create` - Crear carpeta
- `PATCH /folders/rename` - Renombrar carpeta
- `POST /folders/delete` - Eliminar carpeta

## 🔒 Características de Seguridad

1. **Path Traversal Protection** - Valida rutas contra `../`
2. **User Isolation** - Archivos aislados por usuario
3. **Soft Delete** - Preserva datos con flag `active`
4. **Validación de Permisos** - Verifica ownership en todas las operaciones

## 📊 Ventajas del Diseño

### Para Subcarpetas

- **Efficient Queries** - Búsqueda por ruta completa indexada
- **Recursive Operations** - Renombrado/eliminación automática de hijos
- **Flexible Hierarchy** - Profundidad ilimitada de carpetas

### Para Archivos

- **Rich Metadata** - Extensión, tamaño, MIME type
- **Quick Searches** - Índices en ruta, extensión, usuario
- **Storage Analytics** - Estadísticas automáticas

### Para el Sistema

- **Data Integrity** - Relaciones FK garantizan consistencia
- **Soft Delete** - Recuperación de datos eliminados
- **Auditability** - Timestamps de creación/modificación

## 🎯 Ejemplos de Uso

### Subir estructura completa

```bash
POST /upload-with-path
FormData:
- file: Button.tsx
- path: "mi-proyecto/src/components/Button.tsx"
```

**Resultado en BD:**

```
folders:
- mi-proyecto (parent_id: null)
- src (parent_id: mi-proyecto.id)
- components (parent_id: src.id)

files:
- Button.tsx (folder_id: components.id)
```

### Renombrar afecta jerarquía

```bash
PATCH /folders/rename
{
  "folder_name": "mi-proyecto",
  "new_name": "mi-app"
}
```

**Actualiza automáticamente:**

- `mi-proyecto` → `mi-app`
- `mi-proyecto/src` → `mi-app/src`
- `mi-proyecto/src/components` → `mi-app/src/components`

¡El sistema está completamente integrado y listo para manejar estructuras de carpetas complejas con total control en la base de datos! 🎉
