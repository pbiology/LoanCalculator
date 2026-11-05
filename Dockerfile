FROM python:3.12-alpine
WORKDIR /srv
COPY server.py ./
COPY app/ ./app/
# Make sure the server can read the files, whatever permissions they had on the host
RUN chmod -R a+rX /srv && mkdir -p /data
ENV DATA_DIR=/data PORT=8000 PYTHONUNBUFFERED=1
VOLUME /data
EXPOSE 8000
CMD ["python", "server.py"]
