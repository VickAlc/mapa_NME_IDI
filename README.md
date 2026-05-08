# Mapa Curricular — Ingeniería en Diseño Industrial en Competencias Profesionales

Aplicación de escritorio para que los tutores académicos den seguimiento al avance curricular de sus alumnos de **Ingeniería en Diseño Industrial en Competencias Profesionales**. Permite registrar alumnos, marcar visualmente el estado de cada materia del plan de estudios, y llevar control de servicio social, créditos deportivos, beca, TOEFL, actividades extracurriculares y comentarios.

Construida en **Python + customtkinter** con persistencia local en **SQLite**.

## Características

- Mapa curricular completo con los 3 ciclos y las 2 estadías de la carrera.
- Clic izquierdo en una materia para avanzar su estado: *No cursada → Aprobada → Pendiente → Reprobada → No cursada*.
- Clic derecho para regresar inmediatamente a *No cursada*.
- Código de colores: verde (Aprobada), amarillo (Pendiente), rojo (Reprobada), blanco (No cursada).
- Registro y eliminación de alumnos con matrícula como identificador único.
- Seguimiento de:
  - Servicio Social (Sí/No)
  - TOEFL (Sí/No)
  - Créditos deportivos (entero de 0 a 999)
  - Beca (Sí/No) con campo de nombre de beca cuando aplica
  - Actividades extracurriculares (lista con actividad y fecha)
  - Comentarios libres sobre el alumno
  - Datos personales: teléfono del alumno, teléfono de un familiar, número de Seguro Social
  - Fotografía del alumno: se carga **automáticamente** desde la carpeta `fotos/` (si existe un archivo nombrado como la matrícula del alumno) o se toma con la cámara web (interna o externa)
  - Número de inscripción calculado automáticamente a partir de la matrícula y la fecha actual (basado en periodos enero-abril, mayo-agosto y septiembre-diciembre)
- Contador automático del avance: aprobadas, pendientes, reprobadas y no cursadas.
- Todos los cambios se guardan automáticamente en una base de datos SQLite local (`mapa_alumnos.db`).
- Migración automática del esquema: si ya tenías una base de datos de una versión anterior, al abrir la nueva versión se le agregan las columnas faltantes sin perder información.

## Requisitos

- Windows 7 o superior (probado en Windows 10/11).
- Si usas el `.exe` generado: **nada más**, ni Python ni librerías.
- Si lo corres desde el código fuente:
  - Python 3.10 o superior.
  - `customtkinter >= 5.2.2`, `opencv-python` y `Pillow` (se instalan automáticamente con `instalar.bat`).
- Para tomar fotografías: cámara web (integrada o USB).

## Instalación y ejecución rápida desde código fuente

1. Clona o descarga el repositorio.
2. Crea el entorno virtual `mapa_env` en la raíz del proyecto:
   ```cmd
   python -m venv mapa_env
   ```
3. Doble clic en `instalar.bat` para instalar las dependencias.
4. Doble clic en `ejecutar.bat` para abrir la aplicación.

## Generar el ejecutable (.exe) para Windows

Si quieres compartir la aplicación con otros docentes que **no tienen Python instalado**:

1. Asegúrate de haber corrido `instalar.bat` al menos una vez.
2. Doble clic en `compilar_exe.bat`.
3. Espera 1–3 minutos mientras PyInstaller genera el ejecutable.
4. El archivo estará en `dist\MapaCurricular.exe`. Cópialo a cualquier PC Windows; se ejecuta con doble clic.

La primera vez que alguien ejecuta el `.exe`, se crea automáticamente el archivo `mapa_alumnos.db` junto al ejecutable. **Recomendación:** cada docente debe tener el `.exe` y su propio `.db` en una carpeta dedicada.

## Uso básico

1. Escribe una matrícula en el campo superior y presiona `Enter` o el botón **Buscar**.
2. Si el alumno no existe, la app ofrecerá registrarlo.
3. Haz clic en las materias para marcar su estado.
4. Ajusta servicio social, TOEFL, créditos, beca y nombre de beca en el panel derecho — se guardan automáticamente.
5. Usa los botones superiores **Datos**, **Comentarios** y **Actividades extracurriculares** para capturar información adicional. **Datos** te permite registrar teléfonos, número de Seguro Social, ver el número de inscripción calculado y tomar la fotografía del alumno con la cámara web.
6. El botón **Reiniciar estados** borra todo el avance académico del alumno activo (no lo elimina).
7. **Eliminar alumno** borra el alumno y todo su historial permanentemente.

## Carpeta `fotos/` (carga automática de imágenes)

Si colocas una carpeta llamada **`fotos`** junto al ejecutable (o junto a los archivos `.py` si corres desde el código fuente), el programa cargará la fotografía de cada alumno **automáticamente** buscando un archivo cuyo nombre coincida con su matrícula. Soporta `.jpg`, `.jpeg` y `.png` (sin distinción entre mayúsculas y minúsculas).

Por ejemplo, para el alumno con matrícula `25011687`:

```
mapa_NME/
├── MapaCurricular.exe
├── mapa_alumnos.db
└── fotos/
    └── 25011687.jpg     ← se cargara automaticamente
```

Cuando una foto está disponible en la carpeta, tiene prioridad sobre cualquier foto guardada previamente en la base de datos. Para reemplazar una foto, simplemente sustituye el archivo en la carpeta. Si no existe la carpeta o no hay coincidencia, la app permitirá tomar la foto con la cámara web como alternativa.

## Estructura del proyecto

```
mapa_NME/
├── mapa_alumnos.py        # Interfaz grafica (customtkinter)
├── database.py            # Capa de acceso a SQLite
├── curriculum.py          # Definicion del plan de estudios
├── requirements.txt       # Dependencias Python
├── instalar.bat           # Instala las dependencias en mapa_env
├── ejecutar.bat           # Lanza la aplicacion
├── compilar_exe.bat       # Genera MapaCurricular.exe con PyInstaller
├── mapa_alumnos.db        # Base de datos (se crea al primer uso)
├── fotos/                 # (Opcional) Imagenes con nombre = matricula
└── README.md
```

## Modelo de datos

- `alumnos`: matrícula (PK), nombre, servicio_social, creditos_deportivos, beca, nombre_beca, toefl, comentarios, telefono_alumno, telefono_familiar, seguro_social, foto (BLOB JPEG), timestamps.
- `materias_alumno`: matrícula + materia_id → estado (0=No cursada, 1=Aprobada, 2=Reprobada, 3=Pendiente).
- `actividades_extra`: id, matrícula, actividad, fecha.

Todas las relaciones usan `ON DELETE CASCADE`, por lo que eliminar un alumno borra también su historial completo.

## Licencia

Uso académico interno. Adaptar libremente a las necesidades del cuerpo docente.

## Autor

Desarrollado para el seguimiento de tutoría académica en la Universidad Politécnica de Bicentenario (UPB).
