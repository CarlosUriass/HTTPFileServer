# 📚 API Reference - HTTPFileServer

## 🌐 Base URL

```
http://localhost:8000
```

## 🔐 Autenticación

La mayoría de endpoints requieren autenticación JWT. Include el token en el header:

```
Authorization: Bearer <token>
```

---

## 📁 Endpoints de Archivos

### 📂 Listar Archivos y Carpetas

**POST** `/files/list`

Lista todos los archivos y carpetas en un directorio específico del usuario.

**Request Body:**

```json
{
  "path": "carpeta/subcarpeta" // Opcional, "" para raíz
}
```

**Response:**

```json
{
  "files": [
    {
      "name": "documento.pdf",
      "size_bytes": 1048576,
      "size_human": "1.0 MB",
      "last_modified": "2025-09-11T15:30:00",
      "created_at": "2025-09-10T10:15:00",
      "extension": "pdf"
    }
  ],
  "folders": [
    {
      "name": "mi-carpeta",
      "color": "blue",
      "folder_id": 123
    }
  ]
}
```

---

### ⬆️ Subir Archivo Simple

**POST** `/files/upload`

Sube un archivo al directorio especificado del usuario.

**Request (FormData):**

- `file`: Archivo a subir
- `path`: Ruta del directorio (opcional)

**Response:**

```json
{
  "filename": "archivo.txt",
  "status": "uploaded"
}
```

---

### 🗂️ Subir Archivo con Estructura

**POST** `/files/upload-with-path`

Sube un archivo creando automáticamente toda la estructura de carpetas necesaria.

**Request (FormData):**

- `file`: Archivo a subir
- `path`: Ruta completa incluyendo subcarpetas

**Ejemplos de path:**

- `"proyectos/mi-app/src/components/Button.tsx"`
- `"documentos/facturas/2025/enero.pdf"`

**Response:**

```json
{
  "file_id": 456,
  "filename": "Button.tsx",
  "path": "proyectos/mi-app/src/components/Button.tsx",
  "directory": "proyectos/mi-app/src/components",
  "size_bytes": 2048,
  "folder_id": 789,
  "status": "uploaded",
  "message": "Archivo 'Button.tsx' subido exitosamente en 'proyectos/mi-app/src/components'"
}
```

---

### ⬇️ Descargar Archivo

**GET** `/files/download/{filename}`

Descarga un archivo específico.

**Query Parameters:**

- `path`: Ruta del directorio (opcional)

**Response:** Archivo binario

---

### 🏷️ Renombrar Archivo

**PATCH** `/files/rename`

Cambia el nombre de un archivo existente.

**Request Body:**

```json
{
  "filename": "archivo_viejo.txt",
  "new_name": "archivo_nuevo.txt",
  "path": "carpeta/subcarpeta" // Opcional
}
```

**Response:**

```json
{
  "old_name": "archivo_viejo.txt",
  "new_name": "archivo_nuevo.txt",
  "status": "renamed",
  "message": "Archivo renombrado de 'archivo_viejo.txt' a 'archivo_nuevo.txt'"
}
```

---

### 🗑️ Eliminar Archivo

**POST** `/files/delete`

Elimina un archivo del sistema (soft delete en base de datos).

**Request Body:**

```json
{
  "filename": "archivo.txt",
  "path": "carpeta/subcarpeta" // Opcional
}
```

**Response:**

```json
{
  "filepath": "/ruta/completa/archivo.txt",
  "status": "deleted",
  "message": "Archivo eliminado: archivo.txt"
}
```

---

### 🌳 Obtener Estructura de Directorios

**GET** `/files/structure`

Obtiene la estructura jerárquica completa de archivos y carpetas.

**Query Parameters:**

- `path`: Ruta base (opcional)

**Response:**

```json
{
  "structure": {
    "proyectos": {
      "type": "directory",
      "children": {
        "mi-app": {
          "type": "directory",
          "children": {
            "README.md": {
              "type": "file",
              "size": 1024
            }
          }
        }
      }
    }
  },
  "base_path": "",
  "message": "Estructura obtenida exitosamente"
}
```

---

## 📁 Endpoints de Carpetas

### ➕ Crear Carpeta

**POST** `/files/folders/create`

Crea una nueva carpeta en el directorio especificado.

**Request Body:**

```json
{
  "folder_name": "mi-nueva-carpeta",
  "path": "carpeta/padre", // Opcional
  "color": "red" // Opcional, default: "blue"
}
```

**Response:**

```json
{
  "folder_name": "mi-nueva-carpeta",
  "status": "created",
  "folder_id": 123,
  "full_path": "carpeta/padre/mi-nueva-carpeta",
  "color": "red"
}
```

---

### 🏷️ Renombrar Carpeta

**PATCH** `/files/folders/rename`

Cambia el nombre de una carpeta y actualiza automáticamente todas las rutas de subcarpetas.

**Request Body:**

```json
{
  "folder_name": "carpeta-vieja",
  "new_name": "carpeta-nueva",
  "path": "carpeta/padre" // Opcional
}
```

**Response:**

```json
{
  "old_name": "carpeta-vieja",
  "new_name": "carpeta-nueva",
  "status": "renamed"
}
```

---

### 🗑️ Eliminar Carpeta

**POST** `/files/folders/delete`

Elimina una carpeta y todo su contenido (soft delete en base de datos).

**Request Body:**

```json
{
  "folder_name": "carpeta-a-eliminar",
  "path": "carpeta/padre" // Opcional
}
```

**Response:**

```json
{
  "folder": "carpeta-a-eliminar",
  "status": "deleted"
}
```

---

## 👤 Endpoints de Autenticación

### 🔐 Iniciar Sesión

**POST** `/auth/login`

Autentica un usuario y devuelve un token JWT.

**Request Body:**

```json
{
  "email": "usuario@ejemplo.com",
  "password": "mi-contraseña"
}
```

**Response:**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

---

### 📝 Registrar Usuario

**POST** `/auth/register`

Crea una nueva cuenta de usuario.

**Request Body:**

```json
{
  "username": "mi-usuario",
  "email": "usuario@ejemplo.com",
  "password": "mi-contraseña"
}
```

**Response:**

```json
{
  "id": 123,
  "username": "mi-usuario",
  "email": "usuario@ejemplo.com"
}
```

---

## 📊 Códigos de Estado

| Código | Descripción                             |
| ------ | --------------------------------------- |
| 200    | Operación exitosa                       |
| 201    | Recurso creado exitosamente             |
| 400    | Error en la petición (datos inválidos)  |
| 401    | No autorizado (token inválido/faltante) |
| 404    | Recurso no encontrado                   |
| 409    | Conflicto (recurso ya existe)           |
| 500    | Error interno del servidor              |

---

## 🔍 Ejemplos de Uso

### Flujo completo: Subir estructura de proyecto

1. **Autenticar:**

```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "dev@ejemplo.com", "password": "123456"}'
```

2. **Subir archivo con estructura:**

```bash
curl -X POST "http://localhost:8000/files/upload-with-path" \
  -H "Authorization: Bearer <token>" \
  -F "file=@package.json" \
  -F "path=mi-proyecto/package.json"
```

3. **Listar contenido:**

```bash
curl -X POST "http://localhost:8000/files/list" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"path": ""}'
```

4. **Crear carpeta con color:**

```bash
curl -X POST "http://localhost:8000/files/folders/create" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"folder_name": "src", "path": "mi-proyecto", "color": "green"}'
```

---

## 🚨 Consideraciones de Seguridad

- ✅ **Path Traversal Protection**: Se valida que las rutas no contengan `../`
- ✅ **User Isolation**: Cada usuario solo puede acceder a sus propios archivos
- ✅ **Soft Delete**: Los archivos eliminados se preservan en la base de datos
- ✅ **JWT Authentication**: Tokens seguros con expiración configurable

---

## 🎯 Características Especiales

### 🌈 Colores de Carpetas

Las carpetas pueden tener colores personalizados:

- `blue` (por defecto)
- `red`, `green`, `yellow`, `purple`, `orange`, `pink`, `gray`

### 📁 Jerarquía Automática

- Al subir archivos con rutas, se crean automáticamente todas las carpetas padre
- Las operaciones de renombrado actualizan recursivamente las rutas de subcarpetas
- La eliminación de carpetas afecta a todo el contenido hijo

### 📊 Metadatos Ricos

Los archivos incluyen:

- Tamaño en bytes y formato human-readable
- Fechas de creación y modificación
- Extensión de archivo
- Tipo MIME (cuando está disponible)

---

_Documentación generada para HTTPFileServer v1.0 - Sistema de gestión de archivos con base de datos_
