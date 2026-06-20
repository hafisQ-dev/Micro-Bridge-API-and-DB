# 1. Use the official lightweight Python image from the Docker Hub
FROM python:3.10-slim

# 2. Set the working directory inside the container
WORKDIR /app

# 3. Copy the dependencies list and install them without caching build files
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy the application source code into the working directory
COPY main.py .

# 5. Start the FastAPI application using the official 'fastapi run' command on port 8000
CMD ["fastapi", "run", "main.py", "--port", "8000"]
