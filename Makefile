cleanup:
	@rm agent_lab.db 2>/dev/null || true
	@rm temp* 2>/dev/null || true

# Simulation targets load the repo-root .env explicitly, so SIMULATION_LLM_*
# (model, endpoint, API key) and the platform credentials are available without
# relying on the scenario package's dotenv import side effect. Already-exported
# shell variables keep precedence, as with load_dotenv.
SIMULATION_ENV := $(if $(wildcard .env),--env-file .env,)

sync_simulation_evals:
	uv run $(SIMULATION_ENV) --group test python tests/setup_simulation_evals.py

scenario_simulation: sync_simulation_evals
	uv run $(SIMULATION_ENV) --group test pytest tests/simulation/scenario -m agent_test --timeout=1800; status=$$?; $(MAKE) cleanup; exit $$status

langwatch_simulation: sync_simulation_evals
	uv run $(SIMULATION_ENV) --group test pytest tests/simulation/langwatch -m agent_test --timeout=1800; status=$$?; $(MAKE) cleanup; exit $$status

langfuse_simulation: sync_simulation_evals
	uv run $(SIMULATION_ENV) --group test pytest tests/simulation/langfuse -m agent_test --timeout=1800; status=$$?; $(MAKE) cleanup; exit $$status

test_unit:
	uv run --group test pytest tests/unit; status=$$?; $(MAKE) cleanup; exit $$status

test_integration:
	uv run --group test pytest tests/integration; status=$$?; $(MAKE) cleanup; exit $$status

test:
	uv run --group test pytest --cov=agent_lab --cov-report=xml; $(MAKE) cleanup

test_simulations: sync_simulation_evals
	uv run $(SIMULATION_ENV) --group test pytest tests/simulation -m agent_test --timeout=1800; status=$$?; $(MAKE) cleanup; exit $$status

lint:
	uv run ruff check agent_lab tests
	uv run ruff format --check agent_lab tests
