FROM python:3.12-alpine

WORKDIR /app

# Create a non-root user for least-privilege execution
RUN adduser -D -H -s /sbin/nologin appuser

COPY app.py /app/app.py
RUN chown -R appuser:appuser /app

USER appuser

EXPOSE 8081

CMD ["python", "/app/app.py"]
