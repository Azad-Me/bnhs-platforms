
FROM public.ecr.aws/lambda/python:3.12

WORKDIR ${LAMBDA_TASK_ROOT}

COPY requirements.txt .

RUN pip install \
    --no-cache-dir \
    -r requirements.txt \
    --target "${LAMBDA_TASK_ROOT}"

COPY main.py .
COPY app/ ./app/

CMD ["main.handler"]
