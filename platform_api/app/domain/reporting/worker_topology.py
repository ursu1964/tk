from __future__ import annotations


def build_worker_topology(*, environment: str, worker_partition: str, partitions: int, worker_id: str) -> dict:
    return {
        "environment": environment,
        "worker_partition": worker_partition,
        "worker_partitions": partitions,
        "worker_id": worker_id,
        "partition_strategy": "deterministic channel/priority partitioning",
    }
