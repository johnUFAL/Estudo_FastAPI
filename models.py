from sqlalchemy import create_engine, Integer, String, Boolean, Float, ForeignKey, Column # type: ignore
from sqlalchemy.orm import declarative_base, relationship # type: ignore
from sqlalchemy_utils.types import ChoiceType # type: ignore

db = create_engine('sqlite:///banco.db')

Base = declarative_base()

class Usuario(Base):
    __tablename__ = 'usuarios'

    id = Column('id', Integer, primary_key=True, autoincrement=True)
    nome = Column('nome', String)
    email = Column('email', String, nullable=False)
    senha = Column('senha', String)
    ativo = Column('ativo', Boolean)
    admin = Column('admin', Boolean, default=False)

    def __init__(self, nome, email, senha, ativo, admin=False):
        self.nome = nome
        self.email = email
        self.senha = senha
        self.ativo = ativo
        self.admin = admin


class Pedido(Base):
    __tablename__ = 'pedidos'

    # status_PEDIDO = (
    #     ('PENDENTE', 'PENDENTE'),
    #     ('CANCELADO', 'CANCELADO'),
    #     ('FINALIZADO', 'FINALIZADO'),
    # )

    id = Column('id', Integer, primary_key=True, autoincrement=True)
    status= Column('status', String)
    usuario = Column('usuario', ForeignKey('usuarios.id'))
    preco = Column('preco', Float)
    itens = relationship('ItemPedido', cascade='all, delete', )

    usuario_rel = relationship('Usuario', backref='pedidos')

    def __init__(self, usuario, status='PENDENTE', preco=0):
        self.usuario = usuario
        self.status = status
        self.preco = preco

    def calcular_preco(self):
        self.preco = sum(item.preco_unidade * item.quantidade for item in self.itens)

class ItemPedido(Base):
    __tablename__ = 'itens_pedido'

    id = Column('id', Integer, primary_key=True, autoincrement=True)
    quantidade = Column('quantidade', Integer)
    sabor = Column('sabor', String)
    tamanho = Column('tamanho', String)
    preco_unidade = Column('preco_unidade', Float)
    pedido = Column('pedido', ForeignKey('pedidos.id'))

    def __init__(self, quantidade, sabor, tamanho, preco_unidade, pedido):
        self.quantidade = quantidade
        self.sabor = sabor
        self.tamanho = tamanho
        self.preco_unidade = preco_unidade
        self.pedido = pedido

Base.metadata.create_all(db)
    