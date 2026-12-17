# Web del revisor en modo demostración (modo_demo.py).
FROM python:3.13-slim

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 REVISOR_DEMO=1
WORKDIR /app

COPY requirements-revisor.txt ./
RUN pip install --no-cache-dir -r requirements-revisor.txt

COPY revisor ./revisor
COPY herramientas/informes/395.pdf ./herramientas/informes/
COPY ["revisor_diario.py", "modo_demo.py", "estructura_diario.py", "informe_sesion.py", "padron_diputados.json", "DIARIO 25-06-2026 VT COMPLETA.docx", "./"]

RUN useradd --create-home --uid 10001 revisor
USER revisor

EXPOSE 8501
CMD ["sh", "-c", "exec streamlit run revisor_diario.py --server.port ${PORT:-8501} --server.address 0.0.0.0 --server.headless true --server.maxUploadSize 50 --server.fileWatcherType none --browser.gatherUsageStats false --client.toolbarMode viewer --client.showErrorDetails none"]
