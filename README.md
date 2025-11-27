# Talent Acquisition AI

API para aquisição de talentos com IA, utilizando processamento de documentos (OCR) e análise com modelos de linguagem.

## 📋 Pré-requisitos

- Docker
- Docker Compose

## 🚀 Como executar o projeto

### Usando Docker Compose (Recomendado)

1. Clone o repositório:
```bash
git clone https://github.com/Pedro-Marquardt/talent-acquisition-ai.git
cd talent-acquisition-ai
```

2. Execute os containers:
```bash
docker-compose up -d
```

3. A API estará disponível em `http://localhost:8000`

### Parar os containers

```bash
docker-compose down
```

### Ver os logs

```bash
docker-compose logs -f api
```

## 📚 Documentação da API (Swagger)

A documentação interativa da API está disponível através do Swagger UI:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## 🗄️ Banco de Dados

O projeto utiliza MongoDB, que é iniciado automaticamente com o Docker Compose:

- **Porta**: 27017
- **Usuário**: admin
- **Senha**: admin123
- **Database**: talent_acquisition

## 🔧 Tecnologias

- FastAPI
- MongoDB
- Tesseract OCR
- Mistral AI (LLM)
- Docker & Docker Compose