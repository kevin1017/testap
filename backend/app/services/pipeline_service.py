from sqlalchemy.orm import Session

from app.models.models import NodeEdge, Pipeline, PipelineNode


def list_pipelines(
    db: Session, page: int = 1, page_size: int = 20,
    status: str | None = None, name: str | None = None,
) -> tuple[list[Pipeline], int]:
    q = db.query(Pipeline)
    if status:
        q = q.filter(Pipeline.status == status)
    if name:
        q = q.filter(Pipeline.name.ilike(f"%{name}%"))
    total = q.count()
    items = q.order_by(Pipeline.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def get_pipeline(db: Session, pipeline_id: int) -> Pipeline | None:
    return db.query(Pipeline).filter(Pipeline.id == pipeline_id).first()


def create_pipeline(db: Session, user_id: int, **kwargs) -> Pipeline:
    p = Pipeline(created_by=user_id, **kwargs)
    db.add(p)
    db.commit()
    db.refresh(p)
    return p


def update_pipeline(db: Session, pipeline: Pipeline, **kwargs) -> Pipeline:
    for k, v in kwargs.items():
        if v is not None:
            setattr(pipeline, k, v)
    db.commit()
    db.refresh(pipeline)
    return pipeline


def delete_pipeline(db: Session, pipeline: Pipeline) -> None:
    db.delete(pipeline)
    db.commit()


def update_nodes(
    db: Session, pipeline: Pipeline, nodes_data: list[dict], edges_data: list[dict]
) -> Pipeline:
    # Delete existing nodes and edges
    db.query(NodeEdge).filter(NodeEdge.pipeline_id == pipeline.id).delete()
    db.query(PipelineNode).filter(PipelineNode.pipeline_id == pipeline.id).delete()
    db.flush()

    # Create new nodes
    node_id_map: dict[int | None, int] = {}  # temp_id -> real_id
    for nd in nodes_data:
        temp_id = nd.pop("id", None)
        node = PipelineNode(pipeline_id=pipeline.id, **nd)
        db.add(node)
        db.flush()
        if temp_id is not None:
            node_id_map[temp_id] = node.id

    # Create new edges with mapped IDs
    for ed in edges_data:
        src = node_id_map.get(ed["source_node_id"], ed["source_node_id"])
        tgt = node_id_map.get(ed["target_node_id"], ed["target_node_id"])
        edge = NodeEdge(
            pipeline_id=pipeline.id,
            source_node_id=src,
            target_node_id=tgt,
            condition=ed.get("condition", ""),
        )
        db.add(edge)

    db.commit()
    db.refresh(pipeline)
    return pipeline


def update_cron(db: Session, pipeline: Pipeline, cron_expr: str, status: str | None = None) -> Pipeline:
    pipeline.cron_expr = cron_expr
    if status is not None:
        pipeline.status = status
    db.commit()
    db.refresh(pipeline)
    return pipeline
