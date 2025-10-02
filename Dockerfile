# Use the official, stable Python 3.13 runtime as a parent image
FROM python:3.13-slim

# Set the working directory in the container
WORKDIR /app

# Install system dependencies, and then clean up the apt cache to keep the image small
RUN apt-get update && \
    apt-get install -y --no-install-recommends tesseract-ocr && \
    rm -rf /var/lib/apt/lists/*

# Copy the dependencies file and install them
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code into the container
COPY . .

# Expose the port the container is listening on. This is good documentation.
EXPOSE 8080

# Tell the container to run the app using Gunicorn
# Use 0.0.0.0 to allow traffic from outside the container
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "1", "app:app"]