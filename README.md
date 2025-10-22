
# AI Testing Assistant - Fixed Version

## 🚀 What Was Fixed

### Critical Bugs Resolved:
1. **JSON Parsing Errors** - Improved Claude API response parsing with fallback handling
2. **Invalid Selectors** - Fixed element extraction to avoid CSS classes in button text
3. **Test Generation** - Enhanced prompt engineering for reliable test case generation
4. **Screenshot Capture** - Fixed screenshot saving and display functionality
5. **Step Tracking** - Added detailed step-by-step execution tracking
6. **Language** - Converted all UI and messages to English
7. **Fallback Tests** - Improved fallback test generation when AI generation fails

### New Features:
- ✅ Detailed step-by-step test execution tracking
- ✅ Screenshot capture on test failures
- ✅ Comprehensive error reporting with exact failure points
- ✅ Better element discovery using JavaScript evaluation
- ✅ Download report functionality
- ✅ Share report capability
- ✅ Improved UI with collapsible test details
- ✅ Screenshot modal preview

## 📋 Prerequisites

```bash
Python 3.8+
Node.js (optional, for frontend development)
```

## 🔧 Installation

### 1. Clone Repository

```bash
git clone <your-repo>
cd ai-testing-assistant
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install flask flask-cors playwright anthropic python-dotenv
pip install langchain langchain-community langchain-milvus
pip install sentence-transformers

# Install Playwright browsers
playwright install chromium
```

### 4. Configure API Key

Create `.env` file in project root:

```env
CLAUDE_API_KEY=your_anthropic_api_key_here
```

Get your API key from: https://console.anthropic.com/

### 5. Create Required Directories

```bash
mkdir -p logs screenshots videos reports templates
```

### 6. Add HTML Frontend

Save the provided `index.html` to the `templates/` directory:

```bash
# templates/index.html should contain the HTML artifact
```

## 🎯 Usage

### Start the Application

```bash
python app.py
```

The application will start on `http://localhost:5000`

### Running Tests

1. **Open Browser** - Navigate to `http://localhost:5000`

2. **Configure Test** (Configuration Tab):
   - Enter target URL (e.g., `https://www.google.com`)
   - Add business requirements (optional)
   - Add E2E flows (optional)
   - Click "Run AI Test Suite"

3. **Monitor Execution** (Execution Tab):
   - Watch real-time logs
   - See test progress

4. **View Results** (Results Tab):
   - See test statistics
   - Expand individual tests
   - View step-by-step execution
   - Click screenshots to enlarge

5. **Generate Report** (Report Tab):
   - Review AI insights
   - See quality score
   - Download JSON report
   - Share report summary

## 📊 Understanding Test Results

### Test Status
- **✅ Passed** - All steps executed successfully
- **❌ Failed** - One or more steps failed
- **⚠️ Error** - Test setup or execution error

### Step Details
Each test step shows:
- Step number and action type
- Element selector used
- Expected result
- Actual result (pass/fail)
- Error message (if failed)
- Screenshot (if captured)

### Report Sections
1. **Summary Stats** - Pass/fail counts and rates
2. **Overall Assessment** - AI-generated analysis
3. **Quality Score** - 1-10 rating
4. **Key Findings** - Important discoveries
5. **Risk Areas** - Potential problems
6. **Recommendations** - Suggested actions
7. **Test Coverage** - Coverage metrics

## 🔍 Troubleshooting

### No Tests Generated
**Problem**: Test generation fails with JSON error

**Solutions**:
- Check Claude API key is valid
- Verify API has sufficient credits
- Review logs for specific errors
- Fallback tests will be created automatically

### All Tests Failing
**Problem**: 0% pass rate

**Causes**:
1. Invalid target URL
2. Website requires authentication
3. Website uses complex JavaScript
4. Slow page load times

**Solutions**:
- Test with simpler websites first (e.g., example.com)
- Increase timeouts in code
- Check website is publicly accessible
- Review element selectors in logs

### Screenshots Not Showing
**Problem**: Screenshots captured but not displaying

**Solutions**:
- Check `screenshots/` directory exists
- Verify file permissions
- Check browser console for 404 errors
- Ensure Flask is serving files correctly

### Timeout Errors
**Problem**: Elements not found within timeout

**Solutions**:
```python
# In app.py, increase timeouts:
await page.wait_for_selector(selector, timeout=10000)  # 10 seconds
await page.goto(url, timeout=60000)  # 60 seconds
```

## 🎨 Customization

### Modify Test Generation

Edit the prompt in `generate_test_cases()`:

```python
prompt = f"""Your custom instructions here...

Generate test cases for:
- Specific scenarios you want
- Custom validation rules
- Your test strategy

Return JSON...
"""
```

### Add More Element Types

In `analyze_web_page()`:

```python
# Add custom selectors
custom_elements = await page.evaluate('''() => {
    // Your JavaScript code to find elements
    return elements;
}''')
```

### Custom Report Format

In `generate_report()`:

```python
# Add custom metrics
custom_metrics = {
    'your_metric': calculated_value,
    'another_metric': another_value
}
```

## 📁 Project Structure

```
ai-testing-assistant/
├── app.py                  # Main Flask application (UPDATED)
├── templates/
│   └── index.html         # Frontend UI (UPDATED)
├── screenshots/           # Test screenshots
├── logs/                  # Application logs
├── reports/              # Generated reports
├── .env                  # API keys
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## 🔐 Security Notes

- Never commit `.env` file to git
- Keep API keys secure
- Use environment variables for sensitive data
- Review test results before sharing (may contain sensitive URLs)

## 🐛 Known Limitations

1. **Browser Compatibility** - Only Chromium currently supported
2. **Authentication** - No support for login flows yet
3. **JavaScript Heavy Sites** - May have issues with complex SPAs
4. **Rate Limits** - Claude API rate limits apply
5. **Screenshot Size** - Large screenshots may slow down UI

## 🚧 Future Enhancements

- [ ] Support for authenticated testing
- [ ] Video recording of test execution
- [ ] Parallel test execution
- [ ] Multiple browser support
- [ ] Custom test templates
- [ ] CI/CD integration
- [ ] HTML report export
- [ ] PDF report generation
- [ ] Email report delivery

## 📞 Support

If you encounter issues:

1. Check logs in `logs/app.log`
2. Review browser console for errors
3. Verify all dependencies installed
4. Test with simple URLs first
5. Check Claude API status

## 📝 Example Test Run

```bash
# Start application
python app.py

# Open browser to http://localhost:5000

# Enter URL: https://www.google.com
# Click "Run AI Test Suite"

# Expected Results:
# - 15-20 test cases generated
# - Tests for buttons, inputs, links
# - Screenshots on failures
# - Detailed step-by-step execution
# - Comprehensive report with insights
```

## 🎯 Best Practices

1. **Start Simple** - Test with simple websites first
2. **Add Context** - Provide requirements and flows for better tests
3. **Review Logs** - Check execution logs for issues
4. **Iterate** - Refine selectors based on results
5. **Document** - Save successful test configurations

## 📄 License

[Your License Here]

## 👥 Contributors

[Your Name/Team]

---

**Last Updated**: October 22, 2025
**Version**: 2.0 (Fixed)
=======
# AI-Testing-Assistant
Professional Automated Testing with Multi-Agent Architecture &amp; RAG
>>>>>>> 2fc918498fb0e8f14442b3e709bc9ccfbe941dd6
