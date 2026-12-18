FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY member1_data_testing/src ./member1_data_testing/src
COPY member2_ml_model ./member2_ml_model
COPY member3_fact_check ./member3_fact_check
COPY member4_app_integration ./member4_app_integration
ENV PORT=8501
EXPOSE 8501
CMD ["python", "member4_app_integration/run_app.py"]
