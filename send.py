from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
import aio_pika

DATABASE_URL = "postgresql://melman:taller_pass@localhost:5432/mi_proyecto_db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Usuario(Base):
    __tablename__ = "usuarios"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True)
    password = Column(String)


Base.metadata.create_all(bind=engine)

app = FastAPI(title="FastAPI con RabbitMQ - CRUD Completo")

RABBIT_URL = "amqp://admin:password123@127.0.0.1/"


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

#ENvio mensakjes
async def enviar_a_rabbit(mensaje: str):
    try:
        connection = await aio_pika.connect_robust(RABBIT_URL)
        async with connection:
            channel = await connection.channel()
            await channel.declare_queue("unachlidts", durable=True)
            await channel.default_exchange.publish(
                aio_pika.Message(body=mensaje.encode()),
                routing_key="unachlidts"
            )
    except Exception as e:
        print(f"Error conectando a RabbitMQ: {e}")

# rutas

@app.get("/")
async def raiz():

    return {"mensaje": "API Funcionando. Ve a /docs para ver los endpoints."}

@app.get("/usuarios/")
async def listar_todos(db: Session = Depends(get_db)):
    return db.query(Usuario).all()

@app.get("/usuarios/{usuario_id}")
async def obtener_usuario(usuario_id: int, db: Session = Depends(get_db)):

    usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return usuario

@app.post("/registrar/")
async def registrar_usuario(username: str, password: str, db: Session = Depends(get_db)):
   
    nuevo_usuario = Usuario(username=username, password=password)
    try:
        db.add(nuevo_usuario)
        db.commit()
        db.refresh(nuevo_usuario)
        
        await enviar_a_rabbit(f"REGISTRO: Usuario '{username}' creado con ID {nuevo_usuario.id}")
        return {"status": "Guardado", "usuario": nuevo_usuario}
    except Exception:
        db.rollback()
        raise HTTPException(status_code=400, detail="El nombre de usuario ya existe")

@app.put("/editar/{usuario_id}")
async def editar_usuario(usuario_id: int, nuevo_nombre: str, db: Session = Depends(get_db)):

    usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="No se encontró el usuario para editar")

    nombre_viejo = usuario.username
    usuario.username = nuevo_nombre
    db.commit()
    
    await enviar_a_rabbit(f"EDICIÓN: ID {usuario_id} cambió de '{nombre_viejo}' a '{nuevo_nombre}'")
    return {"status": "Actualizado", "antes": nombre_viejo, "ahora": nuevo_nombre}

@app.delete("/eliminar/{usuario_id}")
async def eliminar_usuario(usuario_id: int, db: Session = Depends(get_db)):

    usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    

    if not usuario:
        raise HTTPException(status_code=404, detail=f"No se encontró el usuario con ID {usuario_id}")

    try:
        
        nombre_eliminado = usuario.username
        
        
        db.delete(usuario)
        db.commit()

        
        mensaje_rabbit = f"ELIMINACIÓN: El usuario '{nombre_eliminado}' con ID {usuario_id} fue borrado permanentemente."
        await enviar_a_rabbit(mensaje_rabbit)

        return {"status": "Eliminado correctamente", "id": usuario_id, "usuario": nombre_eliminado}

    except Exception as e:
        db.rollback() 
        raise HTTPException(status_code=500, detail=f"Error al eliminar: {str(e)}")