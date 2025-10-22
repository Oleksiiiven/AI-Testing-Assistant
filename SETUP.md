# AI Testing Assistant - Multi-Agent System Setup

## 🚀 Quick Start

### Option 1: Automatic Installation (Recommended)
```bash
# Run the installation script
python install_dependencies.py

# Or on Windows
install.bat
```

### Option 2: Manual Installation
```bash
# Install core dependencies
pip install flask==3.0.0 flask-cors==4.0.0 anthropic==0.39.0 playwright==1.40.0 requests==2.31.0 beautifulsoup4==4.12.2 python-dotenv==1.0.0

# Install optional dependencies for advanced features
pip install pdfkit jinja2 pillow pandas matplotlib reportlab pytest
```

### Option 3: Using requirements.txt
```bash
pip install -r requirements.txt
```

## 🔧 Configuration

1. **Set up your Claude API key:**
   ```bash
   # Create .env file
   echo "ANTHROPIC_API_KEY=your_api_key_here" > .env
   ```

2. **Install Playwright browsers:**
   ```bash
   playwright install
   ```

## 🎯 Running the Application

```bash
python app.py
```

Then open: http://localhost:5000

## 📋 Features Available

### With All Dependencies Installed:
- ✅ Deep website analysis
- ✅ 50+ comprehensive test generation
- ✅ Video recording and screenshots
- ✅ Professional HTML/PDF reports with charts
- ✅ Auto bug ticket creation
- ✅ E2E Flow Designer
- ✅ Multi-agent coordination

### With Core Dependencies Only:
- ✅ Basic website analysis
- ✅ Test generation (limited)
- ✅ HTML reports (basic)
- ✅ Bug ticket creation (basic)
- ⚠️ PDF reports (fallback to HTML)
- ⚠️ Advanced charts (limited)

## 🐛 Troubleshooting

### Common Issues:

1. **ModuleNotFoundError for pdfkit:**
   - Install: `pip install pdfkit`
   - Or use HTML reports only

2. **ModuleNotFoundError for jinja2:**
   - Install: `pip install jinja2`
   - Or use basic string replacement

3. **Playwright browser not found:**
   - Run: `playwright install`

4. **Permission errors:**
   - Run as administrator (Windows)
   - Use `sudo` (Linux/Mac)

## 📁 Project Structure

```
testing-app/
├── agents/                 # Multi-agent system
│   ├── orchestrator.py    # Master coordinator
│   ├── discovery_agent.py # Website scanner
│   ├── ui_test_agent.py   # UI testing specialist
│   ├── api_test_agent.py  # API testing specialist
│   ├── report_agent.py    # Report generator
│   └── bug_reporter_agent.py # Bug ticket creator
├── utils/                 # Utility modules
│   ├── site_mapper.py     # Website structure analyzer
│   └── flow_executor.py   # E2E flow execution engine
├── reports/               # Generated reports
│   └── templates/         # Report templates
├── static/js/             # Frontend JavaScript
│   └── flow_builder.js    # E2E Flow Designer
├── templates/             # HTML templates
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
└── install_dependencies.py # Installation script
```

## 🎉 You're Ready!

Your AI Testing Assistant is now a professional multi-agent testing system! 🚀
