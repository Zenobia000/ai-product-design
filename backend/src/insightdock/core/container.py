"""CORE 服務的組裝容器：進入點（main.py／worker.py／測試）把 port 的實作傳進來。"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from .access import AccessService
from .audit import AuditService
from .decisions import DecisionService
from .exports import ExportService
from .model_gateway import BudgetPolicy, ModelGateway, RoutingTable
from .ports import JobQueue, ModelClient, Repository
from .projects import ProjectService
from .requirements import RequirementService
from .retraction import RetractionService
from .rounds import RoundService
from .runs import RunService
from .versioning import ObjectService


@dataclass(frozen=True)
class CoreServices:
    """模組只拿 service，不拿 repo（docs/08 規則 4；tests/unit/test_audit_fixes.py::test_core_services_do_not_expose_the_repository 擋）。"""

    access: AccessService
    projects: ProjectService
    objects: ObjectService
    runs: RunService
    gateway: ModelGateway
    decisions: DecisionService
    rounds: RoundService
    requirements: RequirementService
    exports: ExportService
    retractions: RetractionService
    audit: AuditService


def build_core(
    *,
    repo: Repository,
    queue: JobQueue,
    model_client: ModelClient,
    routing: RoutingTable,
    clock: Callable[[], datetime],
    new_id: Callable[[str], str],
    budget: BudgetPolicy | None = None,
) -> CoreServices:
    access = AccessService(repo)
    objects = ObjectService(repo, access, clock, new_id)
    return CoreServices(
        access=access,
        projects=ProjectService(repo, access, clock, new_id),
        objects=objects,
        runs=RunService(repo, queue, access, clock, new_id),
        gateway=ModelGateway(repo, model_client, routing, clock, new_id, budget),
        decisions=DecisionService(repo, access, objects, clock),
        rounds=RoundService(repo, access, objects),
        requirements=RequirementService(access, objects),
        exports=ExportService(repo, clock),
        retractions=RetractionService(repo, access, objects, clock),
        audit=AuditService(repo, access, clock),
    )
