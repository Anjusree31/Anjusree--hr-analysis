#!/bin/bash

# Script to launch the HR Analytics Web Application

echo "=========================================="
echo "HR Analytics Web Application"
echo "=========================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Creating one..."
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
else
    echo "Activating virtual environment..."
    source venv/bin/activate
fi

echo ""
echo "Starting Streamlit web application..."
echo "The application will open in your default web browser."
echo "Press Ctrl+C to stop the server."
echo ""

# Run Streamlit app
streamlit run app.py

