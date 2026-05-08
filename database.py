"""
Capa de base de datos para la aplicación de Mapa Curricular.
Usa SQLite local (archivo .db en el mismo directorio del ejecutable).
"""

import os
import sys
import sqlite3
from datetime import date
from typing import Optional, Dict, List, Tuple

from curriculum import ESTADO_NO_CURSADA


# ---------- Calculo del numero de inscripcion ----------

def _periodo_del_mes(mes: int) -> int:
    """El anio se divide en 3 periodos de 4 meses:
       1: enero-abril, 2: mayo-agosto, 3: septiembre-diciembre."""
    return ((mes - 1) // 4) + 1


def calcular_numero_inscripcion(matricula: str,
                                fecha_actual: Optional[date] = None) -> Optional[int]:
    """Calcula cuantos periodos cuatrimestrales han transcurrido desde el
    ingreso del alumno (incluyendo el periodo actual).

    La matricula sigue el formato AAPP... donde:
      - AA = anio de ingreso (2 digitos -> 20AA)
      - PP = periodo de ingreso (01, 02 o 03)

    Ejemplo: matricula '25011687' significa anio 2025, periodo 1.
    En mayo de 2026 (anio 2026, periodo 2) el alumno lleva 5 inscripciones:
    2025-P1, 2025-P2, 2025-P3, 2026-P1 y 2026-P2.

    Devuelve None si la matricula no tiene un formato valido."""
    mat = (matricula or "").strip()
    if len(mat) < 4 or not mat[:4].isdigit():
        return None
    anio_ingreso = 2000 + int(mat[:2])
    periodo_ingreso = int(mat[2:4])
    if periodo_ingreso not in (1, 2, 3):
        return None

    hoy = fecha_actual or date.today()
    anio_actual = hoy.year
    periodo_actual = _periodo_del_mes(hoy.month)

    # Numero total de periodos transcurridos, incluyendo el actual.
    diff = (anio_actual - anio_ingreso) * 3 + (periodo_actual - periodo_ingreso) + 1
    if diff < 1:
        return None
    return diff


def _base_dir() -> str:
    """Directorio donde reside el ejecutable (o el script en modo desarrollo)."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def _db_path() -> str:
    """Ruta absoluta del archivo de base de datos.

    Cuando el programa corre como script .py, el archivo se coloca junto
    al modulo. Cuando corre como .exe empaquetado con PyInstaller (sys.frozen),
    lo colocamos junto al ejecutable para que los datos persistan entre
    ejecuciones (el directorio de extraccion temporal de PyInstaller se
    borra al cerrar la aplicacion)."""
    return os.path.join(_base_dir(), "mapa_alumnos.db")


# Extensiones soportadas para la carpeta fotos/
_FOTO_EXTENSIONES = (".jpg", ".jpeg", ".png")


def obtener_foto_desde_carpeta(matricula: str) -> Optional[bytes]:
    """Busca una imagen en la carpeta fotos/ junto al ejecutable, cuyo nombre
    base coincida con la matricula del alumno. Devuelve los bytes del archivo
    o None si no se encuentra ninguna coincidencia.

    Acepta extensiones .jpg, .jpeg y .png (sin distinguir mayusculas).
    """
    mat = (matricula or "").strip()
    if not mat:
        return None
    carpeta = os.path.join(_base_dir(), "fotos")
    if not os.path.isdir(carpeta):
        return None
    # Coincidencia case-insensitive de nombre y extension
    objetivo = mat.lower()
    try:
        candidatos = os.listdir(carpeta)
    except OSError:
        return None
    for nombre in candidatos:
        base, ext = os.path.splitext(nombre)
        if base.lower() == objetivo and ext.lower() in _FOTO_EXTENSIONES:
            ruta = os.path.join(carpeta, nombre)
            try:
                with open(ruta, "rb") as f:
                    return f.read()
            except OSError:
                return None
    return None


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(_db_path())
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _columnas_alumnos(conn: sqlite3.Connection) -> List[str]:
    """Devuelve la lista de nombres de columnas de la tabla alumnos."""
    return [r[1] for r in conn.execute("PRAGMA table_info(alumnos)").fetchall()]


def init_db() -> None:
    """Crea las tablas si no existen y aplica migraciones ligeras."""
    with get_connection() as conn:
        c = conn.cursor()
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS alumnos (
                matricula TEXT PRIMARY KEY,
                nombre    TEXT NOT NULL,
                servicio_social     INTEGER NOT NULL DEFAULT 0,
                creditos_deportivos INTEGER NOT NULL DEFAULT 0,
                beca                INTEGER NOT NULL DEFAULT 0,
                nombre_beca         TEXT    NOT NULL DEFAULT '',
                toefl               INTEGER NOT NULL DEFAULT 0,
                comentarios         TEXT    NOT NULL DEFAULT '',
                telefono_alumno     TEXT    NOT NULL DEFAULT '',
                telefono_familiar   TEXT    NOT NULL DEFAULT '',
                seguro_social       TEXT    NOT NULL DEFAULT '',
                foto                BLOB,
                creado_en TEXT DEFAULT (datetime('now','localtime')),
                actualizado_en TEXT DEFAULT (datetime('now','localtime'))
            )
            """
        )
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS materias_alumno (
                matricula  TEXT NOT NULL,
                materia_id TEXT NOT NULL,
                estado     INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (matricula, materia_id),
                FOREIGN KEY (matricula) REFERENCES alumnos(matricula) ON DELETE CASCADE
            )
            """
        )
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS actividades_extra (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                matricula  TEXT NOT NULL,
                actividad  TEXT NOT NULL,
                fecha      TEXT NOT NULL,
                FOREIGN KEY (matricula) REFERENCES alumnos(matricula) ON DELETE CASCADE
            )
            """
        )

        # Migracion: agregar columnas faltantes en bases de datos creadas
        # con versiones previas del esquema.
        cols = _columnas_alumnos(conn)
        if "beca" not in cols:
            c.execute("ALTER TABLE alumnos ADD COLUMN beca INTEGER NOT NULL DEFAULT 0")
        if "nombre_beca" not in cols:
            c.execute("ALTER TABLE alumnos ADD COLUMN nombre_beca TEXT NOT NULL DEFAULT ''")
        if "toefl" not in cols:
            c.execute("ALTER TABLE alumnos ADD COLUMN toefl INTEGER NOT NULL DEFAULT 0")
        if "comentarios" not in cols:
            c.execute("ALTER TABLE alumnos ADD COLUMN comentarios TEXT NOT NULL DEFAULT ''")
        if "telefono_alumno" not in cols:
            c.execute("ALTER TABLE alumnos ADD COLUMN telefono_alumno TEXT NOT NULL DEFAULT ''")
        if "telefono_familiar" not in cols:
            c.execute("ALTER TABLE alumnos ADD COLUMN telefono_familiar TEXT NOT NULL DEFAULT ''")
        if "seguro_social" not in cols:
            c.execute("ALTER TABLE alumnos ADD COLUMN seguro_social TEXT NOT NULL DEFAULT ''")
        if "foto" not in cols:
            c.execute("ALTER TABLE alumnos ADD COLUMN foto BLOB")

        conn.commit()


# ---------- Alumnos ----------

def registrar_alumno(matricula: str, nombre: str) -> None:
    """Registra un nuevo alumno. Lanza sqlite3.IntegrityError si ya existe."""
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO alumnos (matricula, nombre) VALUES (?, ?)",
            (matricula.strip(), nombre.strip()),
        )
        conn.commit()


def eliminar_alumno(matricula: str) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM alumnos WHERE matricula = ?", (matricula.strip(),))
        conn.commit()


def obtener_alumno(matricula: str) -> Optional[Dict]:
    """Devuelve el registro del alumno como dict, o None si no existe."""
    with get_connection() as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT matricula, nombre, servicio_social, creditos_deportivos, "
            "       beca, nombre_beca, toefl, comentarios, "
            "       telefono_alumno, telefono_familiar, seguro_social, foto "
            "FROM alumnos WHERE matricula = ?",
            (matricula.strip(),),
        ).fetchone()
        return dict(row) if row else None


def listar_alumnos() -> List[Tuple[str, str]]:
    with get_connection() as conn:
        return conn.execute(
            "SELECT matricula, nombre FROM alumnos ORDER BY nombre"
        ).fetchall()


def actualizar_datos_extra(
    matricula: str,
    servicio_social: int,
    creditos_deportivos: int,
    beca: int = 0,
    nombre_beca: str = "",
    toefl: int = 0,
) -> None:
    """Actualiza los campos extra del alumno (servicio social, creditos,
    beca, nombre de la beca y TOEFL)."""
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE alumnos
               SET servicio_social = ?,
                   creditos_deportivos = ?,
                   beca = ?,
                   nombre_beca = ?,
                   toefl = ?,
                   actualizado_en = datetime('now','localtime')
             WHERE matricula = ?
            """,
            (
                int(bool(servicio_social)),
                int(creditos_deportivos),
                int(bool(beca)),
                (nombre_beca or "").strip(),
                int(bool(toefl)),
                matricula.strip(),
            ),
        )
        conn.commit()


def actualizar_comentarios(matricula: str, comentarios: str) -> None:
    """Guarda el texto de comentarios del alumno."""
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE alumnos
               SET comentarios = ?,
                   actualizado_en = datetime('now','localtime')
             WHERE matricula = ?
            """,
            ((comentarios or "").strip(), matricula.strip()),
        )
        conn.commit()


def actualizar_datos_personales(
    matricula: str,
    telefono_alumno: str,
    telefono_familiar: str,
    seguro_social: str,
) -> None:
    """Guarda los telefonos y el numero de seguro social del alumno."""
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE alumnos
               SET telefono_alumno = ?,
                   telefono_familiar = ?,
                   seguro_social = ?,
                   actualizado_en = datetime('now','localtime')
             WHERE matricula = ?
            """,
            (
                (telefono_alumno or "").strip(),
                (telefono_familiar or "").strip(),
                (seguro_social or "").strip(),
                matricula.strip(),
            ),
        )
        conn.commit()


def actualizar_foto(matricula: str, foto_bytes: Optional[bytes]) -> None:
    """Guarda la foto del alumno como BLOB. Si foto_bytes es None, la borra."""
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE alumnos
               SET foto = ?,
                   actualizado_en = datetime('now','localtime')
             WHERE matricula = ?
            """,
            (foto_bytes, matricula.strip()),
        )
        conn.commit()


# ---------- Materias por alumno ----------

def obtener_estados_materias(matricula: str) -> Dict[str, int]:
    """Devuelve un diccionario {materia_id: estado} para el alumno."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT materia_id, estado FROM materias_alumno WHERE matricula = ?",
            (matricula.strip(),),
        ).fetchall()
        return {r[0]: r[1] for r in rows}


def actualizar_estado_materia(matricula: str, materia_id: str, estado: int) -> None:
    """Inserta o actualiza el estado de una materia para un alumno."""
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO materias_alumno (matricula, materia_id, estado)
            VALUES (?, ?, ?)
            ON CONFLICT(matricula, materia_id) DO UPDATE SET estado = excluded.estado
            """,
            (matricula.strip(), materia_id, int(estado)),
        )
        conn.execute(
            "UPDATE alumnos SET actualizado_en = datetime('now','localtime') WHERE matricula = ?",
            (matricula.strip(),),
        )
        conn.commit()


def reiniciar_estados(matricula: str) -> None:
    """Borra todos los estados de materias del alumno, sus actividades
    extracurriculares y restablece los campos extra."""
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM materias_alumno WHERE matricula = ?",
            (matricula.strip(),),
        )
        conn.execute(
            "DELETE FROM actividades_extra WHERE matricula = ?",
            (matricula.strip(),),
        )
        conn.execute(
            "UPDATE alumnos "
            "   SET servicio_social = 0, "
            "       creditos_deportivos = 0, "
            "       beca = 0, "
            "       nombre_beca = '', "
            "       toefl = 0, "
            "       comentarios = '', "
            "       telefono_alumno = '', "
            "       telefono_familiar = '', "
            "       seguro_social = '', "
            "       foto = NULL, "
            "       actualizado_en = datetime('now','localtime') "
            " WHERE matricula = ?",
            (matricula.strip(),),
        )
        conn.commit()


# ---------- Actividades extracurriculares ----------

def obtener_actividades(matricula: str) -> List[Dict]:
    """Devuelve la lista de actividades del alumno ordenadas por fecha."""
    with get_connection() as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT id, actividad, fecha "
            "  FROM actividades_extra "
            " WHERE matricula = ? "
            " ORDER BY fecha DESC, id DESC",
            (matricula.strip(),),
        ).fetchall()
        return [dict(r) for r in rows]


def agregar_actividad(matricula: str, actividad: str, fecha: str) -> int:
    """Agrega una actividad al alumno. Devuelve el id insertado."""
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO actividades_extra (matricula, actividad, fecha) "
            "VALUES (?, ?, ?)",
            (matricula.strip(), actividad.strip(), fecha.strip()),
        )
        conn.execute(
            "UPDATE alumnos SET actualizado_en = datetime('now','localtime') "
            " WHERE matricula = ?",
            (matricula.strip(),),
        )
        conn.commit()
        return int(cur.lastrowid)


def eliminar_actividad(actividad_id: int) -> None:
    """Elimina una actividad por su id."""
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM actividades_extra WHERE id = ?",
            (int(actividad_id),),
        )
        conn.commit()
