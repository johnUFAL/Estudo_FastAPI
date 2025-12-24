from fastapi import Depends, HTTPException # type: ignore
from main import SECRET_KEY, ALGORITHM, oath2_schema
from models import db, Usuario
from sqlalchemy.orm import sessionmaker, Session # type: ignore
from jose import JWTError, jwt # type: ignore

def pegar_session():
    try: 
        Session = sessionmaker(bind=db)
        session = Session()

        yield session
    finally: 
        session.close()

def verificar_token(token: str = Depends(oath2_schema), session: Session = Depends(pegar_session)):
    try:
        dic_info = jwt.decode(token, SECRET_KEY, ALGORITHM)
        id_usuario = int(dic_info.get("sub"))
    except JWTError:
        raise HTTPException(status_code=401, detail="Token inválido ou expirado.")

    usuario = session.query(Usuario).filter(Usuario.id == id_usuario).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")
    return usuario