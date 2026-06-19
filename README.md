# Fitness Buddy Backend

## Overview
This repository contains the backend service for the Fitness Buddy application. It provides a robust, scalable, and secure API to power the user-facing application, specifically focusing on delivering AI-driven fitness assistance.

## The Problem
Providing personalized, intelligent fitness guidance requires a conversational interface that can maintain context, process user data securely, and generate accurate fitness recommendations. Traditional backends often struggle to manage complex, stateful AI workflows while maintaining high performance, security, and developer velocity.

## The Solution
We solve this by leveraging a modern, asynchronous technology stack:
- **High-Performance API:** Built with FastAPI to ensure rapid response times, robust routing, and automatic interactive documentation.
- **Stateful AI Workflows:** Utilizing LangChain and LangGraph integrated with Google GenAI to create a sophisticated, context-aware AI fitness assistant capable of maintaining conversational state.
- **Secure Authentication:** Integrated with Clerk to manage user identity and secure API endpoints seamlessly.
- **Data Persistence:** Using PostgreSQL (via `asyncpg`) for reliable, asynchronous, and scalable data storage.
- **Rate Limiting:** Implemented with SlowAPI to protect the application endpoints from abuse and ensure fair usage.

## Folder Structure
The codebase is organized modularly to separate concerns and maintain readability:

```text
├── app/
│   ├── agent/         # AI agent definitions and logic
│   ├── config/        # Application configuration and environment variables
│   ├── dependencies/  # FastAPI dependency injections (e.g., auth, DB sessions)
│   ├── graph/         # LangGraph state machine definitions
│   ├── middleware/    # Custom middlewares (e.g., CORS, logging)
│   ├── models/        # Database models and Pydantic schemas
│   ├── routes/        # API endpoint definitions (e.g., user, chat)
│   ├── services/      # Core business logic
│   ├── state/         # Application state management
│   ├── tools/         # Tools accessible by the AI agent
│   ├── utils/         # Helper functions and utilities
│   └── main.py        # FastAPI application entry point
├── logs/              # Application log files
├── .env               # Environment variables (not tracked in version control)
├── requirements.txt   # Python dependencies
└── .gitignore         # Git ignore rules
```

## Workflow and Setup

### Prerequisites
- Python 3.10+
- PostgreSQL database
- Clerk Account (for authentication)
- Google Gemini API Key

### Installation

1. **Navigate to the backend directory.**

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   
   # On Windows use:
   venv\Scripts\activate
   
   # On macOS/Linux use:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Configuration:**
   Create a `.env` file in the root directory and configure the necessary variables based on your environment. Typical variables include your database connection URL, Clerk secret keys, and Google GenAI API keys.

### Running the Application

To start the development server with live reloading, run:

```bash
fastapi dev app/main.py
```

### API Documentation
Once the server is running, the interactive API documentation is automatically generated and accessible in your browser (in non-production environments):
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Development Guidelines
- Ensure all new features and API inputs/outputs are properly typed using Pydantic models.
- Adhere to the modular structure when adding new routes, services, or graph components.
- Update `requirements.txt` when adding new external dependencies.
