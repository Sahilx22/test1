import json
import time

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.logger import logger


class LoggingMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request: Request, call_next):

        start_time = time.time()
        method = request.method
        url = str(request.url)
        client_ip = request.client.host if request.client else "unknown"

        try:
            raw_body = await request.body()
            try:
                request_body = json.loads(raw_body)
            except Exception:
                request_body = raw_body.decode(errors="replace")
        except Exception:
            request_body = None

        logger.info(
            "REQUEST  method=%s url=%s ip=%s body=%s",
            method,
            url,
            client_ip,
            request_body,
        )

        try:
            response = await call_next(request)
        except Exception as exc:
            logger.exception("EXCEPTION method=%s url=%s error=%s", method, url, exc)
            raise

        process_time = round(time.time() - start_time, 4)
        logger.info(
            "RESPONSE method=%s url=%s status=%s duration=%ss",
            method,
            url,
            response.status_code,
            process_time,
        )
        response.headers["X-Process-Time"] = str(process_time)
        return response
