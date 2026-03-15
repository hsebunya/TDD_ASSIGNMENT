from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.routes import customers, payments, refunds

app = FastAPI(
    title="Payments API",
    version="1.0.0",
    description="Fake payment server — TDD training project"
)

app.include_router(customers.router)
app.include_router(payments.router)
app.include_router(refunds.router)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(status_code=500, content={"error": "Something went wrong"})
