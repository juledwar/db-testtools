"""Map fixture names to their modules without importing any engines."""

FIXTURE_MODULES = {
    "PostgresContainerFixture": "postgres",
    "SqliteMemoryFixture": "sqlite",
}
