FROM python:3.11-slim

WORKDIR /app

# Install system dependencies including those required for OpenCV and DB
RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    gcc \
    postgresql-client \
    git \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir "numpy<2.0.0" Cython tensorboard
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install --no-cache-dir scipy h5py yacs scikit-learn six gdown Pillow tqdm matplotlib
RUN pip install --no-cache-dir git+https://github.com/KaiyangZhou/deep-person-reid.git

COPY . .

# Expose port
EXPOSE 8000

# Command to run the application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
