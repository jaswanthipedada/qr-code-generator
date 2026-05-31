# Serverless QR Code Generator 🚀

A full-stack serverless web application that takes a URL or text input from a user and dynamically generates a downloadable QR code image.

## How it works:
* **Frontend (`index.html`):** A lightweight user interface that captures input and sends a POST request.
* **Backend (`lambda_function.py`):** An AWS Lambda function that processes the text, generates the QR code asset, and saves it securely in an Amazon S3 bucket.
