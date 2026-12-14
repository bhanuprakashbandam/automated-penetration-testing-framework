from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes.modules import router as modules_router
from api.routes.assessments import router as assessments_router
from api.routes.findings import router as findings_router
from api.routes.assets import router as assets_router
from api.routes.evidence import router as evidence_router
from api.routes.reports import router as reports_router
from api.websocket import router as websocket_router


app = FastAPI(
    title="SurakshaNetra API",
    description="Unified Penetration Testing Framework API",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(modules_router)
app.include_router(assessments_router)
app.include_router(findings_router)
app.include_router(assets_router)
app.include_router(evidence_router)
app.include_router(reports_router)
app.include_router(websocket_router)


@app.get("/")
def root():
    return {
        "status": "success",
        "message": "SurakshaNetra API is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }