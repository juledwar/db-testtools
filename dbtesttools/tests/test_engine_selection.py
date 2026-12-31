import importlib
from unittest.mock import Mock

import fixtures
import testtools

from dbtesttools.engines.postgres import PostgresContainerFixture
from dbtesttools.engines.sqlite import SqliteMemoryFixture
from dbtesttools.fixtures import DatabaseResource
from dbtesttools.tests.models import ModelBase


class TestPickEngineFixture(testtools.TestCase):
    def setUp(self):
        super().setUp()
        self.useFixture(fixtures.EnvironmentVariable("TEST_ENGINE_FIXTURE"))
        # Track the resource's imports even if other tests loaded the engines.
        imports = Mock(wraps=importlib)
        self.useFixture(
            fixtures.MonkeyPatch("dbtesttools.fixtures.importlib", imports)
        )
        self.import_module = imports.import_module

    def test_default_only_imports_sqlite(self):
        resource = DatabaseResource(ModelBase, "dbtesttools.tests.models")
        self.assertIsInstance(
            resource.pick_engine_fixture(), SqliteMemoryFixture
        )
        self.import_module.assert_called_once_with(
            "dbtesttools.engines.sqlite"
        )

    def test_env_override_only_imports_postgres(self):
        self.useFixture(
            fixtures.EnvironmentVariable(
                "TEST_ENGINE_FIXTURE", "PostgresContainerFixture"
            )
        )
        resource = DatabaseResource(
            ModelBase,
            "dbtesttools.tests.models",
            engine_fixture_kwargs={"name": "custom"},
        )
        fixture = resource.pick_engine_fixture()
        self.assertIsInstance(fixture, PostgresContainerFixture)
        self.assertEqual("custom", fixture.name)
        self.import_module.assert_called_once_with(
            "dbtesttools.engines.postgres"
        )

    def test_unknown_fixture_imports_no_engines(self):
        resource = DatabaseResource(
            ModelBase,
            "dbtesttools.tests.models",
            engine_fixture_name="Unknown",
        )
        error = self.assertRaises(AttributeError, resource.pick_engine_fixture)
        self.assertEqual("Unknown not found", str(error))
        self.import_module.assert_not_called()
