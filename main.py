from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from enum import Enum
from datetime import datetime
import uuid

# Crear la aplicación FastAPI
app = FastAPI(
    title="Proyecto TO-DO_Gestor de Tareas Personales_Bryan",
    description="Api para coordinar tareas importantes de Bryan",
    version="1.0.0"
)

# Definir los posibles estados de una tarea
class EstadoTarea(str, Enum):
    PENDIENTE = "pendiente"
    COMPLETADA = "completada"
    ENPROCESO = "enproceso"

# Modelo para crear una nueva tarea
class TareaCrear(BaseModel):
    titulo: str
    descripcion: Optional[str] = None
    estado: EstadoTarea = EstadoTarea.PENDIENTE

# Modelo completo de tarea (incluye campos automáticos)
class Tarea(TareaCrear):
    id: str
    fecha_creacion: datetime

# Base de datos en memoria
tareas_almacen = {}

# Endpoint: Crear nueva tarea
@app.post("Registar tareas", response_model=Tarea, status_code=201, summary="Registar una nueva tarea")
async def crear_tarea(tarea: TareaCrear):
    """
    Crea una nueva tarea con los siguientes datos:
    - **titulo**: Título de la tarea (obligatorio)
    - **descripcion**: Descripción detallada (opcional)
    - **estado**: Estado inicial (pendiente o completada o en proceso)
    """
    # Generar ID único para la tarea
    tarea_id = str(uuid.uuid4())
    
    # Crear la tarea con todos los campos
    nueva_tarea = Tarea(
        id=tarea_id,
        titulo=tarea.titulo,
        descripcion=tarea.descripcion,
        estado=tarea.estado,
        fecha_creacion=datetime.now()
    )
    
    # Almacenar la tarea
    tareas_almacen[tarea_id] = nueva_tarea
    
    return nueva_tarea

# Endpoint: Listar todas las tareas
@app.get("listar tareas", response_model=List[Tarea], summary="Listar todas las tareas registradas.")
async def listar_tareas():
    """
    puede visualizar una lista con todas las tareas registradas en el sistema.
    """
    return list(tareas_almacen.values())

# Endpoint: Obtener tarea por ID
@app.get("Obtener tarea por ID", response_model=Tarea, summary="Obtener tarea específica")
async def obtener_tarea(tarea_id: str):
    """
    Obtiene los detalles de una tarea específica usando su ID único.
    """
    if tarea_id not in tareas_almacen:
        raise HTTPException(
            status_code=404,
            detail=f"Tarea con ID {tarea_id} no encontrada"
        )
    return tareas_almacen[tarea_id]

# Endpoint: Actualizar tarea existente
@app.put("Actualizar tarea por ID", response_model=Tarea, summary="Actualizar el estado o descripción de una tarea existente")
async def actualizar_tarea(tarea_id: str, tarea_actualizada: TareaCrear):
    """
    Actualiza una tarea existente. Permite modificar:
    - **titulo**: Nuevo título
    - **descripcion**: Nueva descripción
    - **estado**: Nuevo estado (pendiente o completada o en proceso)
    """
    if tarea_id not in tareas_almacen:
        raise HTTPException(
            status_code=404,
            detail=f"Tarea con ID {tarea_id} no encontrada"
        )
    
    # Obtener la tarea existente
    tarea = tareas_almacen[tarea_id]
    
    # Actualizar los campos permitidos
    tarea.titulo = tarea_actualizada.titulo
    tarea.descripcion = tarea_actualizada.descripcion
    tarea.estado = tarea_actualizada.estado
    
    return tarea

# Endpoint: Eliminar tarea
@app.delete("Eliminar tarea", status_code=204, summary="Eliminar tarea por ID")
async def eliminar_tarea(tarea_id: str):
    """
    Elimina permanentemente una tarea del sistema usando su ID.
    """
    if tarea_id not in tareas_almacen:
        raise HTTPException(
            status_code=404,
            detail=f"Tarea con ID {tarea_id} no encontrada"
        )
    
    del tareas_almacen[tarea_id]
    return {"mensaje": "Tarea eliminada correctamente"}


# Ejecutar la aplicación
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)