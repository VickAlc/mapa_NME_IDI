"""
Definición del mapa curricular de la carrera
Ingeniería en Diseño Industrial en Competencias Profesionales.

Cada materia tiene un identificador único (id) y un nombre visible.
El id es estable para guardar el estado en la base de datos, aunque
se renombren los textos. Si se cambia algún nombre, respeta el id.
"""

# Estados posibles de cada materia
ESTADO_NO_CURSADA = 0
ESTADO_APROBADA = 1
ESTADO_REPROBADA = 2
ESTADO_PENDIENTE = 3

ESTADO_NOMBRE = {
    ESTADO_NO_CURSADA: "No cursada",
    ESTADO_APROBADA: "Aprobada",
    ESTADO_REPROBADA: "Reprobada",
    ESTADO_PENDIENTE: "Pendiente",
}

# Paleta de colores (fondo, texto)
COLOR_NO_CURSADA = ("#FFFFFF", "#000000")
COLOR_APROBADA   = ("#7ED957", "#000000")
COLOR_REPROBADA  = ("#FF5757", "#FFFFFF")
COLOR_PENDIENTE  = ("#FFD966", "#000000")

ESTADO_COLOR = {
    ESTADO_NO_CURSADA: COLOR_NO_CURSADA,
    ESTADO_APROBADA:   COLOR_APROBADA,
    ESTADO_REPROBADA:  COLOR_REPROBADA,
    ESTADO_PENDIENTE:  COLOR_PENDIENTE,
}

# Orden para el ciclo de clic izquierdo: no->aprobada->pendiente->reprobada->no
CICLO_ESTADOS = [
    ESTADO_NO_CURSADA,
    ESTADO_APROBADA,
    ESTADO_PENDIENTE,
    ESTADO_REPROBADA,
]


# Estructura del plan de estudios.
# Cada "cycle" contiene columnas (cuatrimestres). Cada columna contiene
# una lista de materias. Las materias tipo "estadia" ocupan una columna
# completa y se dibujan con texto vertical.
CURRICULUM = {
    "titulo": "MAPA CURRICULAR INGENIERÍA EN DISEÑO INDUSTRIAL EN COMPETENCIAS PROFESIONALES",
    "ciclos": [
        {
            "nombre": "PRIMER CICLO DE FORMACIÓN",
            "color_encabezado": "#FFE8B0",
            "columnas": [
                {
                    "nombre": "Primer\ncuatrimestre",
                    "materias": [
                        {"id": "c1_m1", "nombre": "INGLÉS I"},
                        {"id": "c1_m2", "nombre": "DESARROLLO HUMANO Y VALORES"},
                        {"id": "c1_m3", "nombre": "FUNDAMENTOS MATEMÁTICOS"},
                        {"id": "c1_m4", "nombre": "INTRODUCCIÓN A LA INGENIERÍA EN DISEÑO INDUSTRIAL"},
                        {"id": "c1_m5", "nombre": "QUÍMICA BÁSICA"},
                        {"id": "c1_m6", "nombre": "DIBUJO TÉCNICO INDUSTRIAL"},
                        {"id": "c1_m7", "nombre": "COMUNICACIÓN Y HABILIDADES DIGITALES"},
                    ],
                },
                {
                    "nombre": "Segundo\ncuatrimestre",
                    "materias": [
                        {"id": "c2_m1", "nombre": "INGLÉS II"},
                        {"id": "c2_m2", "nombre": "HABILIDADES SOCIOEMOCIONALES Y MANEJO DE CONFLICTOS"},
                        {"id": "c2_m3", "nombre": "CÁLCULO DIFERENCIAL"},
                        {"id": "c2_m4", "nombre": "FÍSICA"},
                        {"id": "c2_m5", "nombre": "PROBABILIDAD Y ESTADÍSTICA"},
                        {"id": "c2_m6", "nombre": "SOFTWARE PARA DIBUJO INDUSTRIAL"},
                        {"id": "c2_m7", "nombre": "FUNDAMENTOS DEL DISEÑO"},
                    ],
                },
                {
                    "nombre": "Tercer\ncuatrimestre",
                    "materias": [
                        {"id": "c3_m1", "nombre": "INGLÉS III"},
                        {"id": "c3_m2", "nombre": "DESARROLLO DEL PENSAMIENTO Y TOMA DE DECISIONES"},
                        {"id": "c3_m3", "nombre": "CÁLCULO INTEGRAL"},
                        {"id": "c3_m4", "nombre": "FÍSICA APLICADA PARA INGENIERÍA"},
                        {"id": "c3_m5", "nombre": "METODOLOGÍA DEL DISEÑO E INNOVACIÓN"},
                        {"id": "c3_m6", "nombre": "ANTROPOMETRÍA Y ERGONOMÍA"},
                        {"id": "c3_m7", "nombre": "PROYECTO INTEGRADOR I"},
                    ],
                },
            ],
        },
        {
            "nombre": "SEGUNDO CICLO DE FORMACIÓN",
            "color_encabezado": "#F2B8A2",
            "columnas": [
                {
                    "nombre": "Cuarto\ncuatrimestre",
                    "materias": [
                        {"id": "c4_m1", "nombre": "INGLÉS IV"},
                        {"id": "c4_m2", "nombre": "ÉTICA PROFESIONAL"},
                        {"id": "c4_m3", "nombre": "CÁLCULO DE VARIAS VARIABLES"},
                        {"id": "c4_m4", "nombre": "TIC'S DE LA INDUSTRIA"},
                        {"id": "c4_m5", "nombre": "PROCESOS DE MANUFACTURA"},
                        {"id": "c4_m6", "nombre": "MANTENIMIENTO Y SEGURIDAD INDUSTRIAL"},
                        {"id": "c4_m7", "nombre": "INGENIERÍA DE MATERIALES"},
                    ],
                },
                {
                    "nombre": "Quinto\ncuatrimestre",
                    "materias": [
                        {"id": "c5_m1", "nombre": "INGLÉS V"},
                        {"id": "c5_m2", "nombre": "LIDERAZGO DE EQUIPOS DE ALTO DESEMPEÑO"},
                        {"id": "c5_m3", "nombre": "ECUACIONES DIFERENCIALES"},
                        {"id": "c5_m4", "nombre": "ASEGURAMIENTO DE LA CALIDAD"},
                        {"id": "c5_m5", "nombre": "DISEÑO Y FACTIBILIDAD PARA LA PRODUCCIÓN"},
                        {"id": "c5_m6", "nombre": "INGENIERÍA EN APLICACIÓN DE MATERIALES DE MANUFACTURA I"},
                        {"id": "c5_m7", "nombre": "PROYECTO INTEGRADOR II"},
                    ],
                },
                {
                    "nombre": "Sexto\ncuatrimestre",
                    "tipo": "estadia",
                    "materias": [
                        {
                            "id": "c6_estadia",
                            "nombre": "ESTADÍA",
                            "leyenda": "TÉCNICO SUPERIOR UNIVERSITARIO EN PROCESOS INDUSTRIALES",
                        }
                    ],
                },
            ],
        },
        {
            "nombre": "TERCER CICLO DE FORMACIÓN",
            "color_encabezado": "#F5A25D",
            "columnas": [
                {
                    "nombre": "Séptimo\ncuatrimestre",
                    "materias": [
                        {"id": "c7_m1", "nombre": "INGLÉS VI"},
                        {"id": "c7_m2", "nombre": "HABILIDADES GERENCIALES"},
                        {"id": "c7_m3", "nombre": "INGENIERÍA DE PLANTA"},
                        {"id": "c7_m4", "nombre": "SOFTWARE PARA DIBUJO PARAMÉTRICO"},
                        {"id": "c7_m5", "nombre": "MECÁNICA DE MATERIALES"},
                        {"id": "c7_m6", "nombre": "INGENIERÍA EN APLICACIÓN DE MATERIALES DE MANUFACTURA II"},
                        {"id": "c7_m7", "nombre": "INGENIERÍA ECONÓMICA Y FINANZAS"},
                    ],
                },
                {
                    "nombre": "Octavo\ncuatrimestre",
                    "materias": [
                        {"id": "c8_m1", "nombre": "INGLÉS VII"},
                        {"id": "c8_m2", "nombre": "MERCADOTECNIA"},
                        {"id": "c8_m3", "nombre": "SOFTWARE PARA EL DISEÑO INDUSTRIAL"},
                        {"id": "c8_m4", "nombre": "PROTOTIPADO AVANZADO"},
                        {"id": "c8_m5", "nombre": "MECANISMOS"},
                        {"id": "c8_m6", "nombre": "DISEÑO SUSTENTABLE"},
                        {"id": "c8_m7", "nombre": "INGENIERÍA EN APLICACIÓN DE MATERIALES POLIMÉRICOS"},
                    ],
                },
                {
                    "nombre": "Noveno\ncuatrimestre",
                    "materias": [
                        {"id": "c9_m1", "nombre": "INGLÉS VIII"},
                        {"id": "c9_m2", "nombre": "FORMULACIÓN Y GESTIÓN DE PROYECTOS"},
                        {"id": "c9_m3", "nombre": "NORMATIVIDAD PARA EL DISEÑO INDUSTRIAL"},
                        {"id": "c9_m4", "nombre": "PROSPECTIVA E INNOVACIÓN"},
                        {"id": "c9_m5", "nombre": "SIMULACIÓN Y LABORATORIO INDUSTRIAL"},
                        {"id": "c9_m6", "nombre": "CAPACITACIÓN Y EVALUACIÓN DE COMPETENCIAS INDUSTRIALES"},
                        {"id": "c9_m7", "nombre": "PROYECTO INTEGRADOR III"},
                    ],
                },
                {
                    "nombre": "Décimo\ncuatrimestre",
                    "tipo": "estadia",
                    "materias": [
                        {
                            "id": "c10_estadia",
                            "nombre": "ESTADÍA",
                            "leyenda": "LICENCIATURA EN INGENIERÍA EN DISEÑO INDUSTRIAL",
                        }
                    ],
                },
            ],
        },
    ],
}


def iter_materias():
    """Itera sobre todas las materias (incluidas estadías) del mapa."""
    for ciclo in CURRICULUM["ciclos"]:
        for col in ciclo["columnas"]:
            for m in col["materias"]:
                yield m


def todos_los_ids():
    return [m["id"] for m in iter_materias()]
