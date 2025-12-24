from pydantic import BaseModel # type: ignore
from typing import Optional, List


class UsuarioSchema(BaseModel):
    nome: str
    email: str
    senha: str
    ativo: Optional[bool] = True
    admin: Optional[bool] = False

    class Config:
        from_attributes = True

class PedidoSchema(BaseModel):
    status: str
    usuario_id: int
    preco: float

    class Config:
        from_attributes = True

class LoginSchema(BaseModel):
    email: str
    senha: str

    class Config:
        from_attributes = True

class ItemPedidoSchema(BaseModel):
    quantidade: int
    sabor: str
    tamanho: str
    preco_unidade: float

    class Config:
        from_attributes = True 

class ResponsePedidoSchema(BaseModel):
    id: int
    status: str
    preco: float
    itens: list[ItemPedidoSchema]

    class Config:
        from_attributes = True