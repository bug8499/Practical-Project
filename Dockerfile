FROM continuumio/miniconda3

WORKDIR /app
COPY environment.yml .
RUN conda env create -f environment.yml -v
ENV PATH /opt/conda/envs/drl/bin:$PATH
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app.py","--server.port=8501", "--server.address=0.0.0.0"]

# FROM continuumio/miniconda3

# WORKDIR /app

# COPY environment.yml .

# RUN conda env create -f environment.yml

# ENV PATH=/opt/conda/envs/drl/bin:$PATH

# COPY . .

# EXPOSE 8501

# CMD ["conda", "run", "--no-capture-output", "-n", "drl", "streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.headless=true"]