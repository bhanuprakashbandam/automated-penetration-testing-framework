from core.module_runner import ModuleRunner
from core.module_registry import ModuleRegistry
from core.interfaces import BaseAdapter


class DummyAdapter(BaseAdapter):

    def name(self):
        return "dummy"

    def is_available(self):
        return True

    def execute(self, target, **options):
        return {
            "assets": [{"host": target}],
            "evidence": [],
            "findings": [],
            "errors": [],
            "metadata": {
                "port": options.get("port")
            }
        }


class FailingAdapter(BaseAdapter):

    def name(self):
        return "failing"

    def is_available(self):
        return True

    def execute(self, target, **options):
        raise RuntimeError("test failure")


class UnavailableAdapter(BaseAdapter):

    def name(self):
        return "unavailable"

    def is_available(self):
        return False

    def execute(self, target, **options):
        return {}


def create_registry(adapter):
    registry = ModuleRegistry()

    registry.register(
        adapter=adapter,
        module_id=adapter.name(),
        description="Test module"
    )

    return registry


def test_module_runner_success():

    registry = create_registry(DummyAdapter())
    runner = ModuleRunner(registry)

    result = runner.run(
        module_id="dummy",
        target="127.0.0.1",
        options={"port": 80}
    )

    assert result.status == "COMPLETED"
    assert result.module_id == "dummy"
    assert result.result["assets"][0]["host"] == "127.0.0.1"
    assert result.result["metadata"]["port"] == 80
    assert result.error is None


def test_module_runner_unknown_module():

    registry = ModuleRegistry()
    runner = ModuleRunner(registry)

    result = runner.run(
        module_id="unknown",
        target="127.0.0.1"
    )

    assert result.status == "FAILED"
    assert result.error == "Module not found: unknown"


def test_module_runner_unavailable_module():

    registry = create_registry(UnavailableAdapter())
    runner = ModuleRunner(registry)

    result = runner.run(
        module_id="unavailable",
        target="127.0.0.1"
    )

    assert result.status == "FAILED"
    assert result.error == "Module unavailable: unavailable"


def test_module_runner_adapter_exception():

    registry = create_registry(FailingAdapter())
    runner = ModuleRunner(registry)

    result = runner.run(
        module_id="failing",
        target="127.0.0.1"
    )

    assert result.status == "FAILED"
    assert result.error == "test failure"


def test_module_runner_run_many():

    registry = create_registry(DummyAdapter())
    runner = ModuleRunner(registry)

    results = runner.run_many(
        module_ids=["dummy", "dummy"],
        target="127.0.0.1",
        options={"port": 443}
    )

    assert len(results) == 2
    assert results[0].status == "COMPLETED"
    assert results[1].status == "COMPLETED"