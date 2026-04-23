from __future__ import annotations

from fastapi import APIRouter

from app.gnn import FusionPolicy, TopologyGNN, build_graph_sample, predict_action, predict_root_cause, train
from app.schemas.gnn import (
    GnnFusionPredictionRead,
    GnnPredictRequest,
    GnnPredictionRead,
    GnnTrainRead,
    GnnTrainRequest,
)

router = APIRouter(prefix="/gnn", tags=["gnn"])


@router.post("/predict", response_model=GnnPredictionRead)
def predict(payload: GnnPredictRequest) -> GnnPredictionRead:
    model = TopologyGNN()
    sample = build_graph_sample(
        [node.model_dump() for node in payload.nodes],
        [edge.model_dump() for edge in payload.edges],
        anchor_incident_id=payload.anchor_incident_id,
        scenario=payload.scenario,
    )
    result = predict_root_cause(model, sample)
    return GnnPredictionRead(**result)


@router.post("/fusion/predict", response_model=GnnFusionPredictionRead)
def predict_fusion(payload: GnnPredictRequest) -> GnnFusionPredictionRead:
    sample = build_graph_sample(
        [node.model_dump() for node in payload.nodes],
        [edge.model_dump() for edge in payload.edges],
        anchor_incident_id=payload.anchor_incident_id,
        scenario=payload.scenario,
    )
    result = predict_action(sample, FusionPolicy())
    return GnnFusionPredictionRead(**result)


@router.post("/train", response_model=GnnTrainRead)
def train_model(payload: GnnTrainRequest) -> GnnTrainRead:
    model = TopologyGNN()
    samples = [
        build_graph_sample(
            [node.model_dump() for node in sample.nodes],
            [edge.model_dump() for edge in sample.edges],
            root_node=sample.root_node,
        )
        for sample in payload.samples
    ]
    result = train(model, samples, epochs=payload.epochs)
    return GnnTrainRead(
        status="trained",
        epochs=result["epochs"],
        sample_count=result["samples"],
        loss=float(result["loss"]),
        model_snapshot={
            "node_bias": dict(model.node_bias),
            "edge_weight": {f"{src}->{dst}": weight for (src, dst), weight in model.edge_weight.items()},
        },
    )
