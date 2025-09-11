# 🚀 HTTPFileServer

<div align="center">

![HTTPFileServer Logo](https://img.shields.io/badge/📁-HTTPFileServer-blue?style=for-the-badge&logoColor=white)

**Sistema de gestión de archivos con estructura de carpetas jerárquica**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776ab?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.95+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-13%2B-336791?style=for-the-badge&logo=postgresql&logoColor=white)](https://postgresql.org)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0+-red?style=for-the-badge&logo=sqlalchemy&logoColor=white)](https://sqlalchemy.org)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)
[![Version](https://img.shields.io/badge/Version-v1.0.0-blue?style=for-the-badge)](https://github.com/CarlosUriass/HTTPFileServer/releases)

**Un servidor de archivos HTTP moderno construido con FastAPI y PostgreSQL**

</div>

---

## 🎯 ¿Qué hace HTTPFileServer?

HTTPFileServer es un **sistema de gestión de archivos** que te permite organizar, subir y administrar archivos a través de una **estructura de carpetas jerárquica**, similar a como organizas archivos en tu computadora, pero accesible desde cualquier dispositivo en tu red.

### ✨ Características Principales

🔹 **Subida de archivos con estructura completa**  
Puedes subir un archivo especificando su ruta completa como `mis-proyectos/web-app/docs/archivo.pdf` y el sistema creará automáticamente toda la estructura de carpetas.

🔹 **Organización por carpetas**  
Crea, renombra y elimina carpetas para mantener tus archivos organizados. Cada carpeta puede tener un color personalizado para mejor visualización.

🔹 **Gestión completa de archivos**

- Subir archivos individuales
- Renombrar archivos existentes
- Eliminar archivos cuando ya no los necesites
- Descargar archivos desde cualquier dispositivo

🔹 **Estructura jerárquica ilimitada**  
Puedes crear carpetas dentro de carpetas sin límite de profundidad, como `proyecto/frontend/src/components/buttons/`.

🔹 **Usuarios separados**  
Cada usuario tiene su propio espacio de archivos completamente aislado y seguro.

---

## 📁 Funcionalidades Disponibles

### Gestión de Archivos

| Función               | Descripción                                                    |
| --------------------- | -------------------------------------------------------------- |
| **Subir archivo**     | Sube archivos a la carpeta raíz o especifica una ruta completa |
| **Subir con ruta**    | Crea automáticamente la estructura de carpetas al subir        |
| **Descargar archivo** | Descarga cualquier archivo de tu colección                     |
| **Renombrar archivo** | Cambia el nombre de archivos existentes                        |
| **Eliminar archivo**  | Remueve archivos de forma segura                               |
| **Listar archivos**   | Ve todos tus archivos con información detallada                |

### Gestión de Carpetas

| Función               | Descripción                                   |
| --------------------- | --------------------------------------------- |
| **Crear carpeta**     | Crea nuevas carpetas con color personalizable |
| **Renombrar carpeta** | Cambia el nombre de carpetas existentes       |
| **Eliminar carpeta**  | Remueve carpetas y todo su contenido          |

### Gestión de Usuarios

| Función              | Descripción                              |
| -------------------- | ---------------------------------------- |
| **Registro**         | Crea una cuenta nueva en el sistema      |
| **Inicio de sesión** | Accede a tu espacio personal de archivos |
| **Autenticación**    | Sistema seguro con tokens JWT            |

---

## 🌟 Casos de Uso

### 📚 **Para Estudiantes**

- Organiza tus materias: `universidad/matematicas/examenes/`
- Sube tareas y proyectos desde cualquier dispositivo
- Comparte archivos fácilmente con compañeros

### 💼 **Para Profesionales**

- Gestiona documentos por proyecto: `clientes/empresa-abc/contratos/`
- Accede a tus archivos desde la oficina o casa
- Mantén versiones organizadas de documentos importantes

### 🏠 **Para Uso Personal**

- Organiza fotos familiares: `fotos/2025/vacaciones/`
- Guarda documentos importantes: `documentos/impuestos/2025/`
- Comparte archivos entre dispositivos de la familia

### 👨‍💻 **Para Desarrolladores**

- Organiza proyectos: `proyectos/mi-app/documentacion/`
- Almacena recursos y assets
- Mantén backups de configuraciones

---

## 🔒 Seguridad

- **Aislamiento de usuarios**: Cada usuario solo ve y accede a sus propios archivos
- **Autenticación segura**: Sistema de login con tokens JWT
- **Protección de rutas**: Previene accesos no autorizados con validación de paths

---

<div align="center">

**Hecho con ❤️ por [Carlos Urias](https://github.com/CarlosUriass)**

</div>
