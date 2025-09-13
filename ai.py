from flask import Flask, request, jsonify
import sqlite3
import re
import os

app = Flask(__name__)

# Database Setup
def init_db():
    """Initialize SQLite database with sample data."""
    if not os.path.exists('campus.db'):
        conn = sqlite3.connect('campus.db')
        c = conn.cursor()
        
        # Create tables
        c.execute('''CREATE TABLE schedules 
                    (id INTEGER PRIMARY KEY, course_name TEXT, time TEXT, location TEXT)''')
        c.execute('''CREATE TABLE dining 
                    (id INTEGER PRIMARY KEY, menu_item TEXT, location TEXT, hours TEXT)''')
        c.execute('''CREATE TABLE library 
                    (id INTEGER PRIMARY KEY, resource TEXT, availability TEXT, hours TEXT)''')
        
        # Insert sample data
        c.execute("INSERT INTO schedules (course_name, time, location) VALUES (?, ?, ?)", 
                 ("CS101", "10:00 AM - 11:30 AM", "Room 101"))
        c.execute("INSERT INTO dining (menu_item, location, hours) VALUES (?, ?, ?)", 
                 ("Pizza", "Main Cafeteria", "11:00 AM - 8:00 PM"))
        c.execute("INSERT INTO library (resource, availability, hours) VALUES (?, ?, ?)", 
                 ("Study Room A", "Available", "8:00 AM - 10:00 PM"))
        
        conn.commit()
        conn.close()

# Chatbot Logic (Rule-based NLP)
def process_query(query):
    """Process user query and return response based on intent."""
    query = query.lower().strip()
    
    # Intent recognition using regex
    if re.search(r'\b(schedule|class|course)\b', query):
        conn = sqlite3.connect('campus.db')
        c = conn.cursor()
        c.execute("SELECT course_name, time, location FROM schedules")
        results = c.fetchall()
        conn.close()
        if results:
            response = "Here are the class schedules:\n"
            for course in results:
                response += f"{course[0]} at {course[1]} in {course[2]}\n"
        else:
            response = "No schedules found."
        return response
    
    elif re.search(r'\b(dining|menu|food)\b', query):
        conn = sqlite3.connect('campus.db')
        c = conn.cursor()
        c.execute("SELECT menu_item, location, hours FROM dining")
        results = c.fetchall()
        conn.close()
        if results:
            response = "Today's dining options:\n"
            for item in results:
                response += f"{item[0]} at {item[1]}, open {item[2]}\n"
        else:
            response = "No dining information available."
        return response
    
    elif re.search(r'\b(library|book|study room)\b', query):
        conn = sqlite3.connect('campus.db')
        c = conn.cursor()
        c.execute("SELECT resource, availability, hours FROM library")
        results = c.fetchall()
        conn.close()
        if results:
            response = "Library resources:\n"
            for resource in results:
                response += f"{resource[0]} ({resource[1]}) open {resource[2]}\n"
        else:
            response = "No library information available."
        return response
    
    else:
        return "Sorry, I didn't understand your query. Try asking about schedules, dining, or library services."

# Flask API Endpoints
@app.route('/api/chat', methods=['POST'])
def chat():
    """API endpoint to handle chatbot queries."""
    data = request.get_json()
    query = data.get('query', '')
    if not query:
        return jsonify({'error': 'No query provided'}), 400
    response = process_query(query)
    return jsonify({'response': response})

@app.route('/api/schedules', methods=['GET'])
def get_schedules():
    """API endpoint to fetch schedules."""
    conn = sqlite3.connect('campus.db')
    c = conn.cursor()
    c.execute("SELECT course_name, time, location FROM schedules")
    results = c.fetchall()
    conn.close()
    return jsonify([{'course_name': r[0], 'time': r[1], 'location': r[2]} for r in results])

@app.route('/api/dining', methods=['GET'])
def get_dining():
    """API endpoint to fetch dining information."""
    conn = sqlite3.connect('campus.db')
    c = conn.cursor()
    c.execute("SELECT menu_item, location, hours FROM dining")
    results = c.fetchall()
    conn.close()
    return jsonify([{'menu_item': r[0], 'location': r[1], 'hours': r[2]} for r in results])

@app.route('/api/library', methods=['GET'])
def get_library():
    """API endpoint to fetch library information."""
    conn = sqlite3.connect('campus.db')
    c = conn.cursor()
    c.execute("SELECT resource, availability, hours FROM library")
    results = c.fetchall()
    conn.close()
    return jsonify([{'resource': r[0], 'availability': r[1], 'hours': r[2]} for r in results])

# Command-line Interface for Testing
def cli_interface():
    """Simple command-line interface for testing the chatbot."""
    print("Welcome to Smart Campus Assistant! Type 'exit' to quit.")
    while True:
        query = input("Your query: ")
        if query.lower() == 'exit':
            print("Goodbye!")
            break
        response = process_query(query)
        print("Assistant:", response)

# Main Execution
if __name__ == '__main__':
    init_db()  # Initialize database with sample data
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'cli':
        cli_interface()  # Run CLI for testing
    else:
        app.run(debug=True, host='0.0.0.0', port=5000)  # Run Flask server