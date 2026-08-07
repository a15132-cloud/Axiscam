"""Definiciones de tools (Capa 4 + una meta-tool de Capa 5) para el loop de
tool-use de Claude. Los nombres y firmas siguen exactamente la especificacion
del proyecto.
"""

from __future__ import annotations

from anthropic.types import ToolParam

TOOLS: list[ToolParam] = [
    {
        "name": "consultar_base_conocimiento",
        "description": (
            "Consulta la base de conocimiento de manufactura (Capa 5) para saber que "
            "herramienta, estrategia de Mastercam y velocidades/avances corresponden a un "
            "feature y material dados. Usar ANTES de generar_trayectoria_mastercam para "
            "tomar una decision informada, y explicarle el razonamiento al usuario."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "tipo_feature": {
                    "type": "string",
                    "enum": [
                        "barreno", "barreno_roscado", "chaflan", "redondeo", "bolsillo",
                        "ranura", "escalon", "contorno_exterior", "superficie_revolucion",
                        "rosca_exterior",
                    ],
                },
                "material": {"type": "string", "description": "Nombre o id del material, ej. 'Aluminio 6061'"},
                "diametro_objetivo_mm": {"type": "number", "description": "Si aplica (barrenos, roscas)"},
            },
            "required": ["tipo_feature", "material"],
        },
    },
    {
        "name": "crear_boceto_solidworks",
        "description": "Crea un boceto 2D en SolidWorks sobre un plano de referencia, listo para extruir.",
        "input_schema": {
            "type": "object",
            "properties": {
                "plano_referencia": {"type": "string", "enum": ["XY", "XZ", "YZ"]},
                "geometria": {
                    "type": "array",
                    "description": "Lista de entidades geometricas del boceto",
                    "items": {
                        "type": "object",
                        "properties": {
                            "tipo": {"type": "string", "enum": ["rectangulo", "circulo", "linea", "arco"]},
                            "parametros": {"type": "object"},
                        },
                        "required": ["tipo", "parametros"],
                    },
                },
            },
            "required": ["plano_referencia", "geometria"],
        },
    },
    {
        "name": "extruir_solidworks",
        "description": "Extruye un boceto existente para crear o remover material (boss/cut extrude).",
        "input_schema": {
            "type": "object",
            "properties": {
                "boceto_id": {"type": "string"},
                "distancia_mm": {"type": "number"},
                "operacion": {
                    "type": "string",
                    "enum": ["agregar_material", "remover_material"],
                    "default": "agregar_material",
                },
            },
            "required": ["boceto_id", "distancia_mm"],
        },
    },
    {
        "name": "agregar_feature_solidworks",
        "description": "Agrega un feature parametrico al modelo: barreno, chaflan, redondeo o rosca.",
        "input_schema": {
            "type": "object",
            "properties": {
                "tipo": {
                    "type": "string",
                    "enum": ["barreno", "chaflan", "redondeo", "rosca"],
                },
                "parametros": {
                    "type": "object",
                    "description": "Ej. {diametro_mm, profundidad_mm, posicion_x_mm, posicion_y_mm} para barreno",
                },
            },
            "required": ["tipo", "parametros"],
        },
    },
    {
        "name": "exportar_modelo_solidworks",
        "description": "Exporta el modelo 3D terminado a un formato compatible con Mastercam.",
        "input_schema": {
            "type": "object",
            "properties": {
                "formato": {"type": "string", "enum": ["STEP", "IGES", "PARASOLID"]},
            },
            "required": ["formato"],
        },
    },
    {
        "name": "importar_a_mastercam",
        "description": "Importa el modelo exportado de SolidWorks a una sesion de Mastercam.",
        "input_schema": {
            "type": "object",
            "properties": {
                "archivo_id": {
                    "type": "string",
                    "description": "El archivo_id devuelto por exportar_modelo_solidworks",
                },
            },
            "required": ["archivo_id"],
        },
    },
    {
        "name": "generar_trayectoria_mastercam",
        "description": (
            "Genera una trayectoria de corte en Mastercam para un feature. Llamar "
            "consultar_base_conocimiento antes para elegir estrategia/herramienta con criterio."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "estrategia": {"type": "string", "description": "Ej. 'Dynamic Mill (Pocket)', 'Drill'"},
                "herramienta": {"type": "string", "description": "Id de herramienta de la base de conocimiento"},
                "material": {"type": "string"},
            },
            "required": ["estrategia", "herramienta", "material"],
        },
    },
    {
        "name": "simular_maquinado_mastercam",
        "description": "Corre la simulacion de maquinado sobre las trayectorias generadas hasta el momento.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "exportar_codigo_g_mastercam",
        "description": (
            "Exporta el codigo G final con el postprocesador de la maquina CNC destino. "
            "SOLO se ejecuta si el usuario ya aprobo explicitamente la simulacion de "
            "maquinado -- nunca se debe intentar antes de esa aprobacion."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "postprocesador": {
                    "type": "string",
                    "description": "Ej. 'haas_vf2_mill', 'fanuc_generico_mill', 'haas_st20_torno'",
                },
            },
            "required": ["postprocesador"],
        },
    },
]

NOMBRES_TOOLS = {t["name"] for t in TOOLS}
