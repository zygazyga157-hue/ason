#!/usr/bin/env python3
"""
Simple Flask web application example using the Ancient Science of Numbers library.

Run with: python examples/simple_web_app.py
Then visit: http://localhost:5000
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from flask import Flask, render_template_string, request, jsonify
    FLASK_AVAILABLE = True
except ImportError:
    FLASK_AVAILABLE = False
    print("Flask not installed. Install with: pip install flask")

from ancient_science_of_numbers import analyze_name, analyze_birth, full_analysis

if FLASK_AVAILABLE:
    app = Flask(__name__)
    
    # HTML Template
    HTML_TEMPLATE = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Ancient Science of Numbers - Web App</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                max-width: 800px;
                margin: 50px auto;
                padding: 20px;
                background: #f5f5f5;
            }
            .container {
                background: white;
                padding: 30px;
                border-radius: 10px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }
            h1 { color: #333; }
            .form-group {
                margin: 20px 0;
            }
            label {
                display: block;
                margin-bottom: 5px;
                font-weight: bold;
            }
            input {
                width: 100%;
                padding: 10px;
                border: 1px solid #ddd;
                border-radius: 5px;
                font-size: 16px;
            }
            button {
                background: #4CAF50;
                color: white;
                padding: 12px 30px;
                border: none;
                border-radius: 5px;
                cursor: pointer;
                font-size: 16px;
            }
            button:hover {
                background: #45a049;
            }
            .result {
                margin-top: 30px;
                padding: 20px;
                background: #f9f9f9;
                border-radius: 5px;
                border-left: 4px solid #4CAF50;
            }
            .result h2 {
                color: #4CAF50;
                margin-top: 0;
            }
            .number-box {
                display: inline-block;
                background: #4CAF50;
                color: white;
                padding: 10px 20px;
                border-radius: 5px;
                font-size: 24px;
                font-weight: bold;
                margin: 10px 5px;
            }
            .harmony-yes {
                color: #4CAF50;
                font-weight: bold;
            }
            .harmony-no {
                color: #f44336;
                font-weight: bold;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🔢 Ancient Science of Numbers</h1>
            <p>Enter your name and birth date to get a numerology analysis.</p>
            
            <form method="POST">
                <div class="form-group">
                    <label>Full Name:</label>
                    <input type="text" name="name" placeholder="John Doe" required>
                </div>
                <div class="form-group">
                    <label>Birth Day:</label>
                    <input type="number" name="day" min="1" max="31" placeholder="15" required>
                </div>
                <div class="form-group">
                    <label>Birth Month (optional):</label>
                    <input type="number" name="month" min="1" max="12" placeholder="8">
                </div>
                <div class="form-group">
                    <label>Birth Year (optional):</label>
                    <input type="number" name="year" min="1900" max="2100" placeholder="1990">
                </div>
                <button type="submit">Analyze</button>
            </form>
            
            {% if result %}
            <div class="result">
                <h2>Analysis Results</h2>
                
                <h3>Name Analysis</h3>
                <p><strong>Name Number:</strong> <span class="number-box">{{ result.name_number }}</span></p>
                <p><strong>Color:</strong> {{ result.color }}</p>
                <p><strong>Keynote:</strong> {{ result.keynote }}</p>
                <p><strong>Cornerstone:</strong> {{ result.cornerstone }} ({{ result.cornerstone_number }})</p>
                <p><strong>Capstone:</strong> {{ result.capstone }} ({{ result.capstone_number }})</p>
                
                {% if result.birth_number %}
                <h3>Birth Analysis</h3>
                <p><strong>Birth Number:</strong> <span class="number-box">{{ result.birth_number }}</span></p>
                <p><strong>Birth Color:</strong> {{ result.birth_color }}</p>
                
                <h3>Harmony</h3>
                {% if result.in_harmony %}
                <p class="harmony-yes">✓ Name and Birth are IN HARMONY!</p>
                {% else %}
                <p class="harmony-no">✗ Name and Birth are NOT in harmony</p>
                {% endif %}
                {% endif %}
            </div>
            {% endif %}
        </div>
    </body>
    </html>
    """
    
    @app.route('/', methods=['GET', 'POST'])
    def index():
        result = None
        if request.method == 'POST':
            name = request.form.get('name', '')
            day = int(request.form.get('day', 1))
            month = request.form.get('month')
            year = request.form.get('year')
            
            try:
                # Analyze name
                name_result = analyze_name(name)
                
                # Analyze birth if provided
                birth_result = None
                if day:
                    month_int = int(month) if month else None
                    year_int = int(year) if year else None
                    birth_result = analyze_birth(day, month_int, year_int)
                
                # Check harmony
                in_harmony = False
                if birth_result:
                    from ancient_science_of_numbers.harmonies import are_in_harmony
                    in_harmony = are_in_harmony(name_result.name_number, birth_result.birth_number)
                
                result = {
                    'name_number': name_result.name_number,
                    'color': name_result.color,
                    'keynote': name_result.keynote,
                    'cornerstone': name_result.cornerstone,
                    'cornerstone_number': name_result.cornerstone_number,
                    'capstone': name_result.capstone,
                    'capstone_number': name_result.capstone_number,
                    'birth_number': birth_result.birth_number if birth_result else None,
                    'birth_color': birth_result.color if birth_result else None,
                    'in_harmony': in_harmony,
                }
            except Exception as e:
                result = {'error': str(e)}
        
        return render_template_string(HTML_TEMPLATE, result=result)
    
    @app.route('/api/analyze', methods=['POST'])
    def api_analyze():
        """API endpoint for JSON responses."""
        data = request.get_json()
        name = data.get('name', '')
        day = data.get('day')
        month = data.get('month')
        year = data.get('year')
        
        try:
            name_result = analyze_name(name)
            result = {
                'name': name,
                'name_number': name_result.name_number,
                'color': name_result.color,
                'keynote': name_result.keynote,
                'cornerstone': name_result.cornerstone,
                'capstone': name_result.capstone,
            }
            
            if day:
                birth_result = analyze_birth(day, month, year)
                result['birth_number'] = birth_result.birth_number
                result['birth_color'] = birth_result.color
                
                from ancient_science_of_numbers.harmonies import are_in_harmony
                result['in_harmony'] = are_in_harmony(name_result.name_number, birth_result.birth_number)
            
            return jsonify(result)
        except Exception as e:
            return jsonify({'error': str(e)}), 400
    
    if __name__ == '__main__':
        print("\n" + "="*60)
        print("Ancient Science of Numbers - Web App")
        print("="*60)
        print("Starting server on http://localhost:5000")
        print("Press Ctrl+C to stop")
        print("="*60 + "\n")
        app.run(debug=True, host='0.0.0.0', port=5000)

else:
    print("\nTo use this web app example, install Flask:")
    print("  pip install flask")
    print("\nThen run:")
    print("  python examples/simple_web_app.py")

