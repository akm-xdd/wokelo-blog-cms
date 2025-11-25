# app/main.py
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError, HTTPException
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from app.api.v1 import posts, public, tags, activity, media, auth
from app.db.session import engine
from app.db.init_db import init_db
from app.schemas.common import ErrorResponse
from sqlmodel.ext.asyncio.session import AsyncSession
from fastapi.openapi.utils import get_openapi
from fastapi.middleware.cors import CORSMiddleware
from app.services.storage.supabase import SupabaseStorage
import httpx


storage_client = None
auth_client = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global auth_client, storage_client

    auth_client = httpx.AsyncClient(
        timeout=httpx.Timeout(10),
        limits=httpx.Limits(max_connections=20, max_keepalive_connections=10),
        follow_redirects=True
    )
    storage_client = SupabaseStorage()

    async with AsyncSession(engine) as session:
        await init_db(session)
    yield

    await auth_client.aclose()


app = FastAPI(title="Wokelo Blog CMS", lifespan=lifespan)

origins = [
    "http://localhost:4000",
    "http://localhost:3000",
    "127.0.0.1:4000",
    "127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            success=False,
            error=exc.detail,
            details=None
        ).model_dump()
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    for error in exc.errors():
        errors.append({
            "loc": error["loc"],
            "msg": error["msg"],
            "type": error["type"]
        })

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=ErrorResponse(
            success=False,
            error="Validation Error",
            details={"errors": errors}
        ).model_dump()
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=ErrorResponse(
            success=False,
            error="Internal Server Error",
            details={"message": str(exc)}
        ).model_dump()
    )


app.include_router(posts.router, prefix="/api/v1")
app.include_router(public.router, prefix="/api/v1")
app.include_router(tags.router, prefix="/api/v1")
app.include_router(activity.router, prefix="/api/v1")
app.include_router(media.router, prefix="/api/v1")

app.include_router(auth.router, prefix="/api/v1")

@app.get("/")
def health_check():
    return {"status": "ok"}


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title="Wokelo Blog CMS API",
        version="1.0.0",
        description="Blog CMS with FastAPI and SQLModel",
        routes=app.routes,
    )

    # Define ErrorResponse schema
    error_response_schema = {
        "type": "object",
        "properties": {
            "success": {"type": "boolean", "example": False},
            "error": {"type": "string", "example": "Error message"},
            "details": {
                "anyOf": [
                    {"type": "object"},
                    {"type": "null"}
                ],
                "example": None
            }
        },
        "required": ["success", "error"]
    }

    # Add ErrorResponse to components/schemas
    if "components" not in openapi_schema:
        openapi_schema["components"] = {}
    if "schemas" not in openapi_schema["components"]:
        openapi_schema["components"]["schemas"] = {}

    openapi_schema["components"]["schemas"]["ErrorResponse"] = error_response_schema

    # Add error responses to all endpoints
    for path_data in openapi_schema["paths"].values():
        for operation in path_data.values():
            if isinstance(operation, dict) and "responses" in operation:
                # Add 400 Bad Request
                if "400" not in operation["responses"]:
                    operation["responses"]["400"] = {
                        "description": "Bad Request",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/ErrorResponse"}
                            }
                        }
                    }

                # Add 404 Not Found
                if "404" not in operation["responses"]:
                    operation["responses"]["404"] = {
                        "description": "Not Found",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/ErrorResponse"}
                            }
                        }
                    }

                # Override 422 Validation Error with custom schema
                operation["responses"]["422"] = {
                    "description": "Validation Error",
                    "content": {
                        "application/json": {
                            "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                            "example": {
                                "success": False,
                                "error": "Validation Error",
                                "details": {
                                    "errors": [
                                        {
                                            "loc": ["body", "field_name"],
                                            "msg": "field required",
                                            "type": "value_error.missing"
                                        }
                                    ]
                                }
                            }
                        }
                    }
                }

                # Add 500 Internal Server Error
                if "500" not in operation["responses"]:
                    operation["responses"]["500"] = {
                        "description": "Internal Server Error",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/ErrorResponse"}
                            }
                        }
                    }

    app.openapi_schema = openapi_schema
    return app.openapi_schema




app.openapi = custom_openapi