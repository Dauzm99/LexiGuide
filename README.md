# LexiGuide

## Project Overview

LexiGuide is a Python-based application designed to analyze legal documents. It leverages OCR (Optical Character Recognition) to extract text from various document formats, including PDFs, images, and DOCX files. The extracted text is then processed using Google's generative AI models to provide insights and summaries.

## Key Features & Benefits

*   **Document Format Support:** Handles PDFs, images (via OCR), and DOCX files.
*   **OCR Integration:** Employs Tesseract OCR for accurate text extraction from images.
*   **AI-Powered Analysis:** Utilizes Google's generative AI to analyze and summarize legal documents.
*   **Flask Web Interface:** Provides a user-friendly web interface for document upload and analysis.
*   **Dockerized Deployment:** Easily deployable using Docker.

## Prerequisites & Dependencies

Before you begin, ensure you have the following installed:

*   **Python 3.13 or higher:**  [Python Downloads](https://www.python.org/downloads/)
*   **Docker:** [Docker Installation Guide](https://docs.docker.com/get-docker/)
*   **Tesseract OCR:** [Tesseract Installation Guide](https://tesseract-ocr.github.io/tessdoc/Installation.html) (Ensure the Tesseract executable is in your system's PATH or configure `pytesseract.pytesseract.tesseract_cmd` in `app.py`)
*   **Google Cloud Account:** For accessing Google's generative AI APIs. You'll need to create an API key.

Dependencies are managed using `requirements.txt`.

## Installation & Setup Instructions

1.  **Clone the repository:**

    ```bash
    git clone <repository_url>
    cd LexiGuide
    ```

2.  **Create a virtual environment (recommended):**

    ```bash
    python3 -m venv venv
    source venv/bin/activate  # On Linux/macOS
    venv\Scripts\activate  # On Windows
    ```

3.  **Install dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

4.  **Set up environment variables:**

    *   Create a `.env` file in the project root directory.
    *   Add your Google API key:

        ```
        GOOGLE_API_KEY=<your_google_api_key>
        ```

    *   (Optional) Configure Tesseract path (Windows):

        ```
        TESSERACT_PATH=C:\Program Files\Tesseract-OCR\tesseract.exe
        ```
        If not set and on windows, ensure to modify app.py `pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'` and set to correct path.

5.  **Run the application:**

    ```bash
    python app.py
    ```

    The application will be accessible at `http://127.0.0.1:5000/` by default.

6. **Docker Deployment:**

   Build the Docker image:

    ```bash
    docker build -t lexiguide .
    ```

   Run the Docker container:
    ```bash
    docker run -p 5000:5000 -e GOOGLE_API_KEY=<your_google_api_key> lexiguide
    ```

   The application will be accessible at `http://localhost:5000/`.

## Usage Examples

1.  **Access the web interface:**  Open your web browser and navigate to `http://127.0.0.1:5000/`.

2.  **Upload a document:**  Use the file upload form to upload a PDF, image, or DOCX file.

3.  **Analyze the document:**  Click the "Analyze" button to submit the document for analysis.

4.  **View the results:**  The analysis results will be displayed on the page.

## Configuration Options

*   **`GOOGLE_API_KEY`:**  (Environment variable) Your Google Generative AI API key. Required for AI-powered analysis.
*   **`TESSERACT_PATH`:** (Environment variable, optional) The path to the Tesseract OCR executable.  Required if Tesseract is not in your system's PATH and you're using Windows.  Also can be configured directly within `app.py` in the line `pytesseract.pytesseract.tesseract_cmd`.

## Project Structure

```
├── .gitignore          # Specifies intentionally untracked files that Git should ignore
├── Dockerfile          # Instructions for building a Docker image
├── Procfile            # Specifies the command to run the application on Heroku or Render
├── app.py              # Main Flask application file
├── render-build.sh     # Build script for Render deployment
├── requirements.txt    # List of Python dependencies
└── templates/          # Directory containing HTML templates
    └── index.html      # Main HTML template for the web interface
```

## Contributing Guidelines

We welcome contributions to LexiGuide! To contribute:

1.  Fork the repository.
2.  Create a new branch for your feature or bug fix.
3.  Make your changes and commit them with clear, descriptive commit messages.
4.  Submit a pull request to the main branch.

Please ensure your code adheres to the project's coding style and includes appropriate tests.

## License Information

This project has no specified license. All rights are reserved.

## Acknowledgments

*   [Flask](https://flask.palletsprojects.com/):  A micro web framework for Python.
*   [Tesseract OCR](https://tesseract-ocr.github.io/): An open source optical character recognition engine.
*   [Google Generative AI](https://ai.google.dev/): Google's suite of generative AI models.
*   [Tailwind CSS](https://tailwindcss.com/): For styling the web interface.