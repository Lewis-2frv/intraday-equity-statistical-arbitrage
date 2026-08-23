.PHONY: data run report test validate reproduce clean clean-cache

data:
	python scripts/fetch_public_1m_samples.py

run:
	python scripts/run_pipeline.py

report:
	python scripts/build_report.py

test:
	pytest -q

validate:
	python scripts/validate_results.py

reproduce: run report test validate

clean:
	rm -f results/*.csv results/*.json results/figures/*.png

clean-cache:
	rm -rf .pytest_cache tests/__pycache__ src/crossimpact/__pycache__
