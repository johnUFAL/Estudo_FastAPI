from fastapi import APIRouter, Depends, HTTPException, Header # type: ignore
from fastapi.security import OAuth2PasswordRequestForm # type: ignore
from models import Usuario
from typing import Optional
from dependencies import pegar_session, verificar_token
from main import bcrypt_context, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES, SECRET_KEY
from schemas import UsuarioSchema, LoginSchema
from sqlalchemy.orm import Session # type: ignore
from jose import jwt, JWTError # type: ignore
from datetime import datetime, timedelta, timezone

auth_router = APIRouter(prefix="/auth", tags=["auth"])

def criar_token(id_usuario: int, duracao_token = timedelta(minutes=int(ACCESS_TOKEN_EXPIRE_MINUTES))):
    data_expiracao = datetime.now(timezone.utc) + duracao_token
    dic_info = {"sub": str(id_usuario), "exp": data_expiracao}
    jwt_enconded = jwt.encode(dic_info, SECRET_KEY, ALGORITHM)
    return jwt_enconded

def autenticar_usuario(email, senha, session):
    usuario = session.query(Usuario).filter(Usuario.email == email).first()
    if not usuario:
        return False
    elif not bcrypt_context.verify(senha, usuario.senha):
        return False

    return usuario

@auth_router.get("/")
async def home():
    """
    Essa é a roda padrão de autenticação do nosso sistemas 
    """
    return {"message": "Rota de autenticação funcionando!"}

@auth_router.post('/criar_conta')
async def criar_conta(usuario_schema: UsuarioSchema, session: Session = Depends(pegar_session), token: Optional[str] = Header(None)):
    usuario_autenticado = None

    if token and token.startswith("Bearer "):
        token = token[7:]
    
    if token:
        try: 
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            id_usuario = int(payload.get("sub"))

            if id_usuario:
                usuario_autenticado = session.query(Usuario).filter(Usuario.id == int(id_usuario)).first()
        except (JWTError, ValueError, TypeError):
            pass

    usuario = session.query(Usuario).filter(Usuario.email == usuario_schema.email).first() 

    if usuario:
        raise HTTPException(status_code=400, detail="Email do usuário já cadastrado.")
    
    total_usuarios = session.query(Usuario).count()

    if total_usuarios == 0:
        usuario_final_admin = True
    elif not usuario_autenticado:
        raise HTTPException(status_code=401, detail="Autenticação necessária.")
    elif not usuario_autenticado.admin:
        raise HTTPException(status_code=403, detail="Ação não permitida.")
    else: 
        usuario_final_admin = usuario_schema.admin

    senha_criptografada = bcrypt_context.hash(usuario_schema.senha)
    novo_usuario = Usuario(nome=usuario_schema.nome, email=usuario_schema.email, senha=senha_criptografada, ativo=usuario_schema.ativo, admin=usuario_final_admin)
    
    session.add(novo_usuario)
    session.commit()
    
    return {
        "message": "Usuário criado com sucesso",
        "id": novo_usuario.id,
        "email": novo_usuario.email,
        "admin": novo_usuario.admin,
        "primeiro_usuario": total_usuarios == 0
    }

@auth_router.post('/login')
async def login(login_schema: LoginSchema, session: Session = Depends(pegar_session)):
    usuario = autenticar_usuario(login_schema.email, login_schema.senha, session)

    if not usuario:
        return HTTPException(status_code=404, detail="Usuário não encontrado ou senha incorreta.")
    else:
        access_token = criar_token(usuario.id)
        refresh_token = criar_token(usuario.id, duracao_token=timedelta(days=7))
        return {"access_token": access_token, 
                "refresh_token": refresh_token,
                "token_type": "bearer"
        }
    
@auth_router.post('/login-form')
async def login_form(dados_formualrio: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(pegar_session)):
    usuario = autenticar_usuario(dados_formualrio.username, dados_formualrio.password, session)

    if not usuario:
        return HTTPException(status_code=404, detail="Usuário não encontrado ou senha incorreta.")
    else:
        access_token = criar_token(usuario.id)
        return {"access_token": access_token, 
                "token_type": "bearer"
        }

@auth_router.get('/refresh_token')
async def use_refresh_token(usuario: Usuario = Depends(verificar_token)):
    access_token = criar_token(usuario.id)
    return {"access_token": access_token, 
            "token_type": "bearer"
    }
