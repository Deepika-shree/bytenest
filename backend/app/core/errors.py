import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

log = logging.getLogger("bytenest")


class APIError(Exception):
    def __init__(self, status: int, code: str, message: str, headers: dict | None = None):
        self.status, self.code, self.message, self.headers = status, code, message, headers or {}


def _body(code: str, message: str, fields: dict | None = None) -> dict:
    out: dict = {"error": {"code": code, "message": message}}
    if fields:
        out["error"]["fields"] = fields
    return out


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(APIError)
    async def _api(_: Request, e: APIError):
        return JSONResponse(_body(e.code, e.message), status_code=e.status, headers=e.headers)

    @app.exception_handler(RequestValidationError)
    async def _val(_: Request, e: RequestValidationError):
        fields: dict[str, str] = {}
        for err in e.errors():
            loc = [str(p) for p in err.get("loc", []) if p not in ("body", "query")]
            key = loc[-1] if loc else "request"
            msg = str(err.get("msg", "Invalid value")).removeprefix("Value error, ")
            fields.setdefault(key, msg)  # never echo submitted input
        return JSONResponse(_body("validation_error", "Please check the highlighted fields.", fields), status_code=422)

    @app.exception_handler(StarletteHTTPException)
    async def _http(_: Request, e: StarletteHTTPException):
        msg = {404: "Not found.", 405: "Method not allowed."}.get(e.status_code, "Request failed.")
        return JSONResponse(_body("http_error", msg), status_code=e.status_code)

    @app.exception_handler(Exception)
    async def _unhandled(request: Request, e: Exception):
        log.exception("Unhandled error on %s %s", request.method, request.url.path)
        return JSONResponse(_body("server_error", "Something went wrong on our side. Please try again later."), status_code=500)
