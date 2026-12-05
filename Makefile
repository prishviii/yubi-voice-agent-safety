.PHONY: run test

run:
	@uvicorn app.main:app --host 0.0.0.0 --port 8000 & \
	API_PID=$$!; \
	trap 'kill $$API_PID 2>/dev/null' EXIT INT TERM; \
	streamlit run dashboard/app.py --server.address 0.0.0.0 --server.port 8501

test:
	pytest -q
