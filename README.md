# CineVerdict - Indian Cinema Movie Review & Verdict Website

A modern, simple, and clean movie review and verdict website built with **HTML5, CSS3, JavaScript (ES6+), and Django**.

---

## Key Features

1. **Category Navigation in Header**:
   - Filter movies by Indian film industries with one click:
     - **All Movies** (Default - lists all movies)
     - **Hindi Cinema**
     - **Telugu**
     - **Tamil**
     - **Bengali**
     - **Kannada**
     - **Malayalam**
     - **Punjabi**
   - Instant client-side filtering with sliding red glass capsule + bookmarkable URL support (`?category=telugu`, etc.).

2. **Audience Verdict System**:
   - For every movie, users can cast their verdict from 5 distinct choices:
     - **Peak Cinema** (Absolute Masterpiece)
     - **perfect** (Flawless & Brilliant)
     - **Its Alright** (Decent / One-time watch)
     - **Why ??** (What Were They Thinking?)
     - **Skip Skip Skip** (Don't Waste Your Time)
   - Real-time vote incrementing via AJAX without page reload.
   - Dynamic verdict distribution bar showing percentages for each option.
   - User selections are remembered via LocalStorage.

3. **Community Reviews Feed**:
   - Leave a custom username and written review along with your verdict.
   - View recent verified reviews left by other cinephiles.

4. **Hidden Admin Management (URL Address Bar Only)**:
   - **Zero admin links or buttons on the frontend**. Normal site visitors cannot see or find any admin entry point.
   - You (as the administrator) can access the management portal anytime by typing `/admin/` directly into your browser address bar.
   - In Django Admin: **view**, **add new movies** (with poster upload or URL), **edit**, or **remove/delete** movies and reviews.

5. **Search & Sort**:
   - Live search by movie title, star cast, director, or genre.
   - Sort by Featured / Interleaved, Highest "Peak Cinema" votes, Most Total Votes, or Release Year.

---

## How to Run the Website

### Option 1: Quick Start (Windows)
Double-click `run.bat` in this folder, or open terminal and run:

```bash
python manage.py runserver
```

### Option 2: Step-by-Step
1. Ensure dependencies are present:
   ```bash
   pip install django pillow
   ```
2. Run database migrations:
   ```bash
   python manage.py migrate
   ```
3. Start the server:
   ```bash
   python manage.py runserver
   ```
4. Open your browser:
   - **Frontend Website (Public)**: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
   - **Admin Portal (Private - Type in address bar)**: [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)

---

## Admin Access

- **Direct URL**: `http://127.0.0.1:8000/admin/`
- **Username**: `admin`
- **Password**: `admin123`
