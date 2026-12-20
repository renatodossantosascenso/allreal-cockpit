# Step 3 of the path to operation: package pipeline and cockpit in one versioned container.
# Build (from tech_package):  docker build -f ops/Dockerfile -t allreal-rec:2027.01 .
# Run cockpit:                docker run -p 8501:8501 -v allreal-data:/app/02_notebooks_and_database/data allreal-rec:2027.01
# Run pipeline only:          docker run allreal-rec:2027.01 python 02_notebooks_and_database/run_pipeline.py --no-cockpit
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && python -m ipykernel install --sys-prefix
COPY . .
# Build the data base at image build time, so the container starts with a published, checked snapshot
RUN cd 02_notebooks_and_database && python run_pipeline.py --rebuild
EXPOSE 8501
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health')"
CMD ["streamlit", "run", "04_app/app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true"]
