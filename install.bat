@echo off
echo Installing AI Testing Assistant Dependencies...
echo.

echo Installing core dependencies...
pip install flask==3.0.0 flask-cors==4.0.0 anthropic==0.39.0 playwright==1.40.0 requests==2.31.0 beautifulsoup4==4.12.2 python-dotenv==1.0.0

echo.
echo Installing optional dependencies...
pip install pdfkit jinja2 pillow pandas matplotlib reportlab pytest

echo.
echo Installation complete!
echo To start the application, run: python app.py
echo Then open: http://localhost:5000
pause
