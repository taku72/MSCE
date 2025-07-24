# MSCE Prediction System

## Features
- Admin: Login, logout, create Teacher and Headteacher accounts
- Teacher: Login, logout, upload grades (CSV or individual), generate/download prediction report
- Headteacher: Login, logout, view/download reports
- Error handling with user notifications

## Setup
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Set up the database:
   ```bash
   flask shell
   >>> from app import db, create_app
   >>> app = create_app()
   >>> app.app_context().push()
   >>> db.create_all()
   >>> exit()
   ```
3. Run the app:
   ```bash
   python run.py
   ```
4. Access at [http://localhost:5000](http://localhost:5000)

## Notes
- Place your model .pkl files in the project root.
- Reports are saved in the `reports/` directory.
- Default admin creation can be done via the shell. 