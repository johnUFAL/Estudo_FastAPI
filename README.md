# Fast API Study — Projeto de Estudo 

**Descrição**

Projeto de estudo em FastAPI para aprendizado prático sobre autenticação (JWT), rotas protegidas (OAuth2), SQLAlchemy (ORM) e migrações com Alembic.

---

## Estrutura do projeto

- `main.py` — inicialização do app, leitura do `.env`, configuração do `OAuth2PasswordBearer` e inclusão das rotas.
- `auth_routes.py` — rotas de autenticação: criação de conta, login e refresh de token.
- `order_routes.py` — rotas protegidas para gerenciamento de pedidos e itens.
- `models.py` — modelos SQLAlchemy (`Usuario`, `Pedido`, `ItemPedido`).
- `schemas.py` — validação de entrada/saída com Pydantic.
- `dependencies.py` — dependências (session DB, verificação de token JWT).
- `alembic/` — migrações do banco de dados.
- `.env` — variáveis secretas (NÃO comitar; já listado no `.gitignore`).

---

## Pré-requisitos

- Python 3.8+
- PowerShell (Windows) — comandos abaixo para o ambiente virtual

---

## Como configurar localmente

1. Criar e ativar ambiente virtual (PowerShell):

```powershell
python -m venv venv; venv\Scripts\Activate.ps1
```

2. Instalar dependências (crie `requirements.txt` se desejar):

```powershell
pip install -r requirements.txt
```

3. Criar arquivo `.env` (exemplo):

```
SECRET_KEY=alguma_chave_secreta
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

4. Rodar a aplicação localmente:

```powershell
uvicorn main:app --reload --port 8000
```

5. Alembic (migrações):

```powershell
alembic revision --autogenerate -m "mensagem"; alembic upgrade head
```

---

## Fluxo de autenticação (resumido)

- Criar conta: `POST /auth/criar_conta` (a criação do primeiro usuário vira admin automaticamente).
- Login (JSON): `POST /auth/login` retorna `access_token` e `refresh_token`.
- Login (form): `POST /auth/login-form` (usado pelo `OAuth2PasswordBearer` para obter token via formulário).
- Para rotas protegidas, incluir header:

```
Authorization: Bearer <access_token>
```

Há também a rota de refresh: `GET /auth/refresh_token`.

---

## Endpoints principais

- `GET /order/` — rota base protegida
- `POST /order/pedido` — criar pedido
- `POST /order/pedido/adicionar_item_pedido/{id_pedido}` — adicionar item
- `POST /order/pedido/remover_item_pedido/{id_item_pedido}` — remover item
- `POST /order/pedido/finalizar/{id_pedido}` — finalizar pedido
- `GET /order/listar` — listar todos (apenas admin)
- `GET /order/listar/pedido-usuario` — listar pedidos do usuário autenticado

(Consulte os arquivos de rota para detalhes de payloads e comportamentos.)

---

## Notas de estudo / Possíveis melhorias

- Padronizar `response_model` nas rotas para garantir tipos e esconder dados sensíveis.
- Adicionar testes automáticos (pytest + fixtures para DB em memória).
- Usar `Alembic` sempre que alterar modelos.
- Considerar `Docker` para padronizar ambiente.
- Proteger endpoints de criação de contas (rate limiting) e melhorar políticas de senha.

---

## Segurança e Boas Práticas 

- Nunca comitar o `.env` (já listado em `.gitignore`).
- Não comitar o arquivo `banco.db` (SQLite local) se for sensível.
- Use chaves fortes para `SECRET_KEY` e rotacione tokens quando necessário.
