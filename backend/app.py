from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from utils.database import engine
import models

# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="GRCNC API",
    version="1.0.0",
    description="""
    GRCNC (Governance, Risk, Compliance & Continuous Monitoring) API

    ## Features

    * 🔐 User Authentication and Authorization
    * 📊 System Inventory Management
    * 📝 POA&M (Plan of Action & Milestones) Tracking
    * 📁 Document Management
    * 🔄 Continuous Monitoring Tasks

    ## First Time Setup

    When first setting up the system:
    1. Use the `/api/setup` endpoint to create the initial admin user
    2. Use the token from `/api/token` to authenticate subsequent requests
    3. Create additional users through `/api/users` endpoint
    """,
    contact={
        "name": "GRCNC Support",
        "email": "support@grcnc.example.com",
    },
    license_info={
        "name": "MIT",
    }
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import and include routers
from routes import auth, systems, poam, documents, monitoring

app.include_router(auth.router, prefix="/api", tags=["Authentication"])
app.include_router(systems.router, prefix="/api", tags=["Systems"])
app.include_router(poam.router, prefix="/api", tags=["POA&Ms"])
app.include_router(documents.router, prefix="/api", tags=["Documents"])
app.include_router(monitoring.router, prefix="/api", tags=["Monitoring"])
