# 📂 FastAPI HTTP FILE SERVER

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.95+-009688?logo=fastapi)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Active-success)

Un **servidor HTTP de archivos** ligero y rápido construido con **FastAPI**, pensado para funcionar en un **entorno de red local (LAN)**.  
Permite:

- 📤 **Subir archivos** (`upload`)
- 🗑️ **Eliminar archivos** (`delete`)
- 📥 **Descargar archivos** (`download`)

Ideal para compartir documentos, proyectos o recursos dentro de una misma red doméstica, oficina o laboratorio.

---

## 🚀 Endpoints disponibles

### 🔹 1. Subir archivo

**POST** `/files/upload`

- **Body (form-data):**
  - `file`: archivo a subir.

#### Ejemplo `curl`:

```bash
curl -X POST "http://<IP_SERVIDOR>:8000/files/upload" \
  -F "file=@ejemplo.pdf"
```

---

### 🔹 2. Eliminar archivo

**DELETE** `/files/delete/{filename}`

- **Path Param:**

  - `filename`: nombre del archivo a eliminar.

#### Ejemplo `curl`:

```bash
curl -X DELETE "http://<IP_SERVIDOR>:8000/files/delete/ejemplo.pdf"
```

---

### 🔹 3. Descargar archivo

**GET** `/files/download/{filename}`

- **Path Param:**

  - `filename`: nombre del archivo a descargar.

#### Ejemplo `curl` (guardar con el mismo nombre):

```bash
curl -O "http://<IP_SERVIDOR>:8000/files/download/ejemplo.pdf"
```

#### Ejemplo `curl` (guardar con nombre distinto):

```bash
curl -o mi_descarga.pdf "http://<IP_SERVIDOR>:8000/files/download/ejemplo.pdf"
```

---

## ⚙️ Instalación y ejecución

1. Clonar el repositorio:

   ```bash
   git clone https://github.com/CarlosUriass/HTTPFileServer.git
   cd HTTPFileServer
   ```

2. Crear entorno virtual e instalar dependencias:

   ```bash
   python -m venv venv
   source venv/bin/activate   # Linux/Mac
   venv\Scripts\activate      # Windows
   pip install -r requirements.txt
   ```

3. Ejecutar el servidor en la red local:

   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

   > ⚠️ Con `--host 0.0.0.0`, el servidor será accesible desde cualquier dispositivo conectado a la misma red LAN.
   > Usa la **IP local de tu máquina** en los clientes, por ejemplo:
   > `http://192.168.1.100:8000`

---

## 🧑‍💻 Autor

Desarrollado por **Carlos Urias** ✨

---

## 📜 Licencia

Este proyecto está bajo licencia [MIT](LICENSE).
