.PHONY: install test up run
install:
	python3 -m pip install -r requirements-dev.txt
test:
	python3 -m unittest tests.test_model
up:
	docker compose up --build -d --wait --wait-timeout 300
run:
	streamlit run app.py --server.address=127.0.0.1 --server.port=8502 --server.headless=true --browser.gatherUsageStats=false
