FROM python:3.11.2-slim-bullseye
WORKDIR /app
COPY hash_sketch hash_sketch
COPY tests tests
RUN test "$(python3 -V)" = "Python 3.11.2"
CMD ["python3", "-B", "-m", "unittest", "discover", "-s", "tests", "-v"]
