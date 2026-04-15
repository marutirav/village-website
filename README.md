# Village Management Website

A simple full-stack web application for managing village members using Flask, HTML, CSS, JavaScript, and SQLite.

## Features

- User authentication (login/logout)
- Add new village members with validation
- View and search members, delete members
- Population statistics dashboard
- Media upload (photos with descriptions), delete media
- Village main members display
- Gram Panchayat image
- Work management system (pending and completed works)
- Multi-language support (English, Hindi, Marathi)
- Responsive design

## Project Structure

```
village-management/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── village_management.db  # SQLite database (created automatically)
├── templates/             # HTML templates
│   ├── login.html
│   ├── home.html         # Added members section and image
│   ├── add_member.html
│   ├── members.html      # Added delete functionality
│   ├── media.html        # Added delete functionality
│   ├── add_work.html     # New: Add work form
│   └── works.html        # New: View works
├── static/                # Static files
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   ├── script.js
│   │   └── language.js
│   └── uploads/           # Uploaded media files
└── README.md
```

## Installation and Setup

1. **Clone or download the project files**

2. **Install Python dependencies:**
   ```
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```
   python app.py
   ```

4. **Access the application:**
   Open your web browser and go to `http://127.0.0.1:5000/`

## Default Login Credentials

- Username: `admin`
- Password: `password`

## Database Schema

### users table
- id (INTEGER PRIMARY KEY)
- username (TEXT UNIQUE)
- password (TEXT)

### members table
- id (INTEGER PRIMARY KEY)
- name (TEXT)
- gender (TEXT)
- age (INTEGER)
- dob (TEXT)
- aadhar (TEXT UNIQUE)
- pan (TEXT)
- address (TEXT)

### works table
- id (INTEGER PRIMARY KEY)
- title (TEXT)
- description (TEXT)
- status (TEXT)  # 'pending' or 'done'
- date (TEXT)
- file_name (TEXT)

## Usage

1. **Login:** Use the default credentials to log in.
2. **Dashboard:** View population statistics and recent media.
3. **Add Member:** Fill in the form to add a new village member. Aadhar validation ensures uniqueness.
4. **View Members:** Browse all members or search by name/Aadhar.
5. **Media:** Upload photos and videos, view them in a gallery.
6. **Language:** Switch between English, Hindi, and Marathi.

## Technologies Used

- **Backend:** Python Flask
- **Frontend:** HTML, CSS, JavaScript
- **Database:** SQLite
- **Styling:** Custom CSS with responsive design

## Notes

- The application runs in debug mode for development.
- Uploaded files are stored in the `uploads/` directory.
- Age is automatically calculated from Date of Birth.
- Aadhar numbers must be unique and 12 digits.
- PAN format validation is implemented.