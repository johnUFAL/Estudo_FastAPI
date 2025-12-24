from fastapi import APIRouter, Depends, HTTPException # type: ignore
from sqlalchemy.orm import Session # type: ignore
from dependencies import pegar_session, verificar_token
from schemas import PedidoSchema, ItemPedidoSchema, ResponsePedidoSchema
from models import Pedido, Usuario, ItemPedido
from typing import List

order_router = APIRouter(prefix="/order", tags=["order"], dependencies={Depends(verificar_token)})

@order_router.get("/")
async def pedidos():
    """
    Essa é a roda padrão de pedidos do nosso sistemas. Todas as rotas dos pedidos precisam de autenticação 
    """
    return {"message": "Lista de pedidos"}

@order_router.post("/pedido")
async def criar_pedido(pedido_schema: PedidoSchema, session: Session = Depends(pegar_session)):
    novo_pedido = Pedido(usuario=pedido_schema.usuario_id, status=pedido_schema.status, preco=pedido_schema.preco)
    session.add(novo_pedido)
    session.commit()
    return {
        "message": "Pedido criado com sucesso",
        "id": novo_pedido.id,
        "status": novo_pedido.status
    }

@order_router.post("/pedido/cancelar/{id_pedido}")
async def cancelar_pedido(id_pedido: int, session: Session = Depends(pegar_session), usuario: Usuario = Depends(verificar_token)):
    pedido = session.query(Pedido).filter(Pedido.id == id_pedido).first()

    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido não encontrado.")
    if not usuario.admin and usuario.id != pedido.usuario:
        raise HTTPException(status_code=403, detail="Ação não permitida.")

    pedido.status = "CANCELADO"
    session.commit()
    return {
        "message": "Pedido cancelado com sucesso",
        "id": pedido.id,
        "status": pedido.status,
        "pedido": pedido
    }

@order_router.get("/listar")
async def listar_pedidos(session: Session = Depends(pegar_session), usuario: Usuario = Depends(verificar_token)):
    if usuario.admin == False:
        raise HTTPException(status_code=403, detail="Ação não permitida.")
    else:
        pedidos = session.query(Pedido).all()
        return {
            "pedidos": pedidos
        }
    
@order_router.post("/pedido/adicionar_item_pedido/{id_pedido}")
async def adicionar_item_pedido(id_pedido: int, item_pedido_schema: ItemPedidoSchema, session: Session = Depends(pegar_session), usuario: Usuario = Depends(verificar_token)):
    pedido = session.query(Pedido).filter(Pedido.id == id_pedido).first()

    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido não encontrado.")
    elif not usuario.admin and usuario.id != pedido.usuario:
        raise HTTPException(status_code=403, detail="Ação não permitida.")

    novo_item = ItemPedido(
        quantidade=item_pedido_schema.quantidade,
        sabor=item_pedido_schema.sabor,
        tamanho=item_pedido_schema.tamanho,
        preco_unidade=item_pedido_schema.preco_unidade,
        pedido=id_pedido
    )

    session.add(novo_item)
    pedido.calcular_preco()
    session.commit()

    return {
        "message": "Item adicionado ao pedido com sucesso",
        "item_id": novo_item.id,
        "pedido_id": pedido.id,
        "preco_total": pedido.preco
    }

@order_router.post("/pedido/remover_item_pedido/{id_item_pedido}")
async def remover_item_pedido(id_item_pedido: int, session: Session = Depends(pegar_session), usuario: Usuario = Depends(verificar_token)):
    item_pedido = session.query(ItemPedido).filter(ItemPedido.id == id_item_pedido).first()
    
    if not item_pedido:
        raise HTTPException(status_code=404, detail="Item no pedido não encontrado.")
    
    pedido = session.query(Pedido).filter(Pedido.id == item_pedido.pedido).first()

    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido associado ao item não encontrado.")

    if not usuario.admin and usuario.id != pedido.usuario:
        raise HTTPException(status_code=403, detail="Ação não permitida.")

    session.delete(item_pedido)
    pedido.calcular_preco()
    session.commit()

    return {
        "message": "Item removido do pedido com sucesso",
        "preco_total": pedido.preco,
        "pedido": pedido
    }

@order_router.post("/pedido/finalizar/{id_pedido}")
async def finalizar_pedido(id_pedido: int, session: Session = Depends(pegar_session), usuario: Usuario = Depends(verificar_token)):
    pedido = session.query(Pedido).filter(Pedido.id == id_pedido).first()

    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido não encontrado.")
    if not usuario.admin and usuario.id != pedido.usuario:
        raise HTTPException(status_code=403, detail="Ação não permitida.")

    pedido.status = "FINALIZADO"
    session.commit()
    return {
        "message": "Pedido finalizado com sucesso",
        "id": pedido.id,
        "status": pedido.status,
        "pedido": pedido
    }

@order_router.get("/pedido/{id_pedido}")
async def visualizar_pedido(id_pedido: int, session: Session = Depends(pegar_session), usuario: Usuario = Depends(verificar_token)):
    pedido = session.query(Pedido).filter(Pedido.id == id_pedido).first()

    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido não encontrado.")
    if not usuario.admin and usuario.id != pedido.usuario:
        raise HTTPException(status_code=403, detail="Ação não permitida.")

    return {
        "quantidade_item_pedido": len(pedido.itens),
        "pedido": pedido
    }

@order_router.get("/listar/pedido-usuario", response_model=List[ResponsePedidoSchema])
async def listar_pedidos(session: Session = Depends(pegar_session), usuario: Usuario = Depends(verificar_token)):
    pedidos = session.query(Pedido).filter(Pedido.usuario == usuario.id).all()
    return pedidos
