# YT Playlist Extractor

A simple, containerized Flask application that extracts metadata from YouTube playlists and saves them as JSON files. It features a lightweight authentication system and a file viewer to inspect saved playlists.

## Features

*   **Playlist Extraction**: Uses `yt-dlp` to fetch playlist metadata (ID, title, video list).
*   **JSON Storage**: Saves extracted playlists as JSON files in a strictly structure local directory.
*   **Authentication**: Simple admin login system protected by environment variables.
*   **Web Interface**: Clean UI to input URLs, list saved files, and view their details.
*   **Dockerized**: Ready for deployment with a production-grade Docker setup.

## Prerequisites

*   Python 3.9+ (for local development)
*   Docker (optional, for containerized run)

## Configuration

The application uses environment variables for configuration. You can create a `.env` file in the root directory:

```bash
# Security
SECRET_KEY=your-super-secret-key-change-this

# Admin Credentials
ADMIN_USERNAME=admin
ADMIN_PASSWORD=yourpassword123
```

_Note: If `ADMIN_PASSWORD` is not set, the app defaults to `password123`._

## Running Locally

1.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

2.  **Run the application:**
    ```bash
    python app.py
    ```

3.  **Access the app:**
    Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.

## Running with Docker

1.  **Build the image:**
    ```bash
    docker build -t yt-playlist-app .
    ```

2.  **Run the container:**
    This command maps port 5000, mounts the data volume (so your saved playlists persist), and passes your environment variables.

    ```bash
    docker run -p 5000:5000 \
      -v $(pwd)/data/playlists:/app/data/playlists \
      --env-file .env \
      yt-playlist-app
    ```

## Project Structure

*   `app.py`: Main Flask application logic.
*   `templates/`: HTML templates for the UI.
*   `data/playlists/`: Directory where extracted JSON files are stored.
*   `Dockerfile`: Configuration for building the Docker image.
