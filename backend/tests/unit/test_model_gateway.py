import pytest

from insightdock.core.contracts import CallOutcome, Route, Sensitivity
from insightdock.core.errors import LocalModelUnavailable
from insightdock.core.model_gateway import RoutingTable


@pytest.mark.parametrize("label", list(Sensitivity))
def test_every_label_routes_onprem_in_demo(env, label):
    result = env.core.gateway.complete(
        project_id="p", run_id="r", sensitivity=label, prompt="內容"
    )
    assert result.route == Route.onprem
    assert env.model.external_call_count() == 0


@pytest.mark.parametrize("label", ["sensitive", "unknown"])
def test_routing_table_refuses_external_for_restricted_labels(label):
    routes = {"sensitive": "onprem", "unknown": "onprem", "exportable": "onprem", label: "external"}
    with pytest.raises(ValueError):
        RoutingTable(routes)


def test_exportable_may_be_routed_external_by_config_but_restricted_never():
    table = RoutingTable({"sensitive": "onprem", "unknown": "onprem", "exportable": "external"})
    assert table.route_for(Sensitivity.exportable) == Route.external
    assert table.route_for(Sensitivity.sensitive) == Route.onprem


def test_routing_table_must_cover_every_label():
    with pytest.raises(ValueError):
        RoutingTable({"sensitive": "onprem", "unknown": "onprem"})


def test_each_call_writes_a_record_without_content(env):
    restricted_text = "受訪者說了機敏內容ABC123"
    env.core.gateway.complete(project_id="p", run_id="r", sensitivity=Sensitivity.sensitive, prompt=restricted_text)
    (rec,) = env.repo.list_model_calls(run_id="r")
    assert rec.outcome == CallOutcome.ok and rec.route == Route.onprem
    assert restricted_text not in rec.model_dump_json()
    assert rec.called_at is not None


def test_local_model_down_does_not_fall_back_to_external_even_for_exportable(env):
    env.model.onprem_available = False
    for label in Sensitivity:
        with pytest.raises(LocalModelUnavailable):
            env.core.gateway.complete(project_id="p", run_id="r", sensitivity=label, prompt="x")
    assert env.model.external_call_count() == 0
    assert all(r.outcome == CallOutcome.error for r in env.repo.list_model_calls(run_id="r"))
