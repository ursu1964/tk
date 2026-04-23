from __future__ import annotations

from fastapi import APIRouter
from fastapi import Query

from app.schemas.modules import ModulePipelineRunRequest, ModulePipelineRunResponse
from app.services.module_registry_service import ModuleRegistryService

router = APIRouter(prefix="/modules", tags=["modules"])


@router.get("/catalog")
def get_module_catalog(scope: str = Query(default="full")) -> dict:
    service = ModuleRegistryService()
    return service.catalog(scope=scope)


@router.post("/pipeline/run", response_model=ModulePipelineRunResponse)
def run_module_pipeline(payload: ModulePipelineRunRequest) -> dict:
    service = ModuleRegistryService()
    return service.run_pipeline(
        pipeline=payload.pipeline,
        input_data=payload.input_data,
        context=payload.context,
    )


@router.post("/production/run", response_model=ModulePipelineRunResponse)
def run_production_core(payload: ModulePipelineRunRequest) -> dict:
    service = ModuleRegistryService()
    return service.run_production_core(
        input_data=payload.input_data,
        context=payload.context,
    )
