# GRCNC (Governance, Risk, Compliance & Continuous Monitoring)

GRCNC is a web-based platform for managing FISMA compliance, system inventory, POA&Ms, and continuous monitoring tasks.

## Features

- Secure user authentication with role-based access control
- System inventory management
- POA&M tracking with Kanban board view
- Document management for compliance documentation
- Continuous monitoring task management
- Basic security metrics dashboard

## Prerequisites

- Python 3.11+
- Node.js (for frontend development)
- Git

## Installation

1. Clone the repository:
```bash
git clone [repository-url]
cd grcnc
```

2. Create and activate the virtual environment:
```bash
# Windows
python -m venv GRCNG-VENV
GRCNG-VENV\Scripts\activate

# Linux/Mac
python -m venv GRCNG-VENV
source GRCNG-VENV/bin/activate
```

3. Install Python dependencies:
```bash
pip install -r requirements.txt
```

4. Initialize the database:
```bash
cd backend
python -c "from models import Base; from utils.database import engine; Base.metadata.create_all(bind=engine)"
```

## Running the Application

1. Start the backend server:
```bash
cd backend
uvicorn app:app --reload --port 8000
```

2. Open the frontend:
- Navigate to the `frontend` directory
- Open `index.html` in a web browser or serve it using a local HTTP server

## API Documentation

Once the backend server is running, you can access the API documentation at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Project Structure

```
grcnc/
├── backend/
│   ├── app.py
│   ├── models.py
│   ├── routes/
│   │   ├── auth.py
│   │   ├── systems.py
│   │   ├── poam.py
│   │   ├── documents.py
│   │   └── monitoring.py
│   └── utils/
│       ├── security.py
│       └── database.py
├── frontend/
│   ├── index.html
│   ├── js/
│   ├── css/
│   └── components/
├── migrations/
├── tests/
└── requirements.txt
```

## Security Considerations

- Change the `SECRET_KEY` in `backend/utils/security.py` before deploying to production
- Enable HTTPS in production
- Implement proper security headers
- Regular security updates for dependencies
- Proper access control and input validation

## Contributing

1. Fork the repository
2. Create your feature branch
3. Commit your changes
4. Push to the branch
5. Create a new Pull Request

## License

[Add your license here]
