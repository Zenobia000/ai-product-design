"""CORE 服務的組裝容器：進入點（main.py／worker.py／測試）把 port 的實作傳進來。"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from .access import AccessService
from .decisions import DecisionService
from .model_gateway import ModelGateway, RoutingTable
from .ports import JobQueue, ModelClient, Repository
from .projects import ProjectService
from .requirements import RequirementService
from .rounds import RoundService
from .runs import RunService
from .versioning import ObjectService


@dataclass(frozen=True)
class CoreServices:
    repo: Repository
    access: AccessService
    projects: ProjectService
    objects: ObjectService
    runs: RunService
    gateway: ModelGateway
    decisions: DecisionService
    rounds: RoundService
    requirements: RequirementService


def build_core(
    *,
    repo: Repository,
    queue: JobQueue,
    model_client: ModelClient,
    routing: RoutingTable,
    clock: Callable[[], datetime],
    new_id: Callable[[str], str],
) -> CoreServices:
    access = AccessService(repo)
    objects = ObjectService(repo, access, clock, new_id)
    return CoreServices(
        repo=repo,
        access=access,
        projects=ProjectService(repo, access, clock, new_id),
        objects=objects,
        runs=RunService(repo, queue, access, clock, new_id),
        gateway=ModelGateway(repo, model_client, routing, clock, new_id),
        decisions=DecisionService(repo, access, objects, clock),
        rounds=RoundService(repo, access, objects),
        requirements=RequirementService(repo, access, objects),
    )
