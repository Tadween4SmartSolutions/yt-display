import os
import json
from flask import Flask, render_template, request, redirect, url_for, abort, session
import yt_dlp
from functools import wraps
import hashlib
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data", "playlists")

os.makedirs(DATA_DIR, exist_ok=True)

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-change-this-in-production')

# Simple authentication
ADMIN_USERNAME = os.environ.get('ADMIN_USERNAME')

# Check for raw password in environment variables first
admin_password = os.environ.get('ADMIN_PASSWORD')
if admin_password:
    ADMIN_PASSWORD_HASH = hashlib.sha256(admin_password.encode()).hexdigest()
else:
    ADMIN_PASSWORD_HASH = os.environ.get('ADMIN_PASSWORD_HASH')


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session or not session['logged_in']:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        # Hash the provided password
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        if username == ADMIN_USERNAME and password_hash == ADMIN_PASSWORD_HASH:
            session['logged_in'] = True
            return redirect(url_for('index'))
        else:
            return render_template('login.html', error='Invalid credentials')
    
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('login'))


def extract_playlist(playlist_url):
    ydl_opts = {
        'quiet': True,
        'extract_flat': True,
        'ignoreerrors': True,
        'playlistend': 500,
        'force_generic_extractor': True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(playlist_url, download=False)

    playlist_id = info.get("id")
    title = info.get("title", "Untitled Playlist")

    videos = []
    for e in info.get("entries", []):
        if not e:
            continue
        videos.append({
            "id": e.get("id"),
            "title": e.get("title"),
            "url": f"https://youtube.com/watch?v={e.get('id')}"
        })

    return {
        "playlist_id": playlist_id,
        "title": title,
        "total_videos": len(videos),
        "videos": videos
    }


@app.route("/", methods=["GET", "POST"])
@login_required
def index():
    if request.method == "POST":
        playlist_url = request.form.get("playlist_url")
        if not playlist_url:
            return redirect(url_for("index"))

        data = extract_playlist(playlist_url)

        file_path = os.path.join(DATA_DIR, f"{data['playlist_id']}.json")
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        return redirect(url_for("list_files"))

    return render_template("index.html")


@app.route("/files")
@login_required
def list_files():
    files_data = []
    for filename in os.listdir(DATA_DIR):
        if filename.endswith(".json"):
            file_path = os.path.join(DATA_DIR, filename)
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    title = data.get("title", filename)
            except Exception:
                title = filename
            
            files_data.append({
                "filename": filename,
                "title": title
            })
    
    # Sort by title
    files_data.sort(key=lambda x: x["title"])
    return render_template("files.html", files=files_data)


@app.route("/files/<filename>")
@login_required
def view_file(filename):
    if not filename.endswith(".json"):
        abort(404)

    file_path = os.path.join(DATA_DIR, filename)
    if not os.path.exists(file_path):
        abort(404)

    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    return render_template("view.html", data=data, filename=filename)


if __name__ == "__main__":
    app.run(debug=True)