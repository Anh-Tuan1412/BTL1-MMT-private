# Chat Application
# Supports login and multi-user chat

import json
import time
import threading
from urllib.parse import unquote_plus

# In-memory storage for messages and sessions
messages = []
sessions = {}  # session_id -> username
lock = threading.Lock()

def create_chatapp():
    from daemon.weaprous import WeApRous
    
    app = WeApRous()
    
    @app.route("/", methods=["GET"])
    def home(headers, body, request):
        """Redirect to login page"""
        return {"redirect": "/login.html"}
    
    @app.route("/login.html", methods=["GET"])
    def login_page(headers, body, request):
        """Serve login page"""
        # Check if already logged in
        cookies = request.cookies
        if 'session_id' in cookies and cookies['session_id'] in sessions:
            return {"redirect": "/chat.html"}
        return None  # Let default handler serve the file
    
    @app.route("/login", methods=["POST"])
    def login(headers, body, request):
        """Handle login"""
        form_data = request.form_data
        username = form_data.get('username', '').strip()
        password = form_data.get('password', '').strip()
        
        # Simple authentication (in production, use proper authentication)
        if username and password:
            # Generate session ID
            import hashlib
            session_id = hashlib.md5((username + str(time.time())).encode()).hexdigest()
            
            # Store session
            with lock:
                sessions[session_id] = username
            
            # Return redirect with cookie
            return {
                "redirect": "/chat.html",
                "cookies": {
                    "session_id": session_id,
                    "username": username
                }
            }
        else:
            return {
                "redirect": "/login.html",
                "status_code": 401
            }
    
    @app.route("/chat.html", methods=["GET"])
    def chat_page(headers, body, request):
        """Serve chat page - check authentication"""
        cookies = request.cookies
        if 'session_id' not in cookies or cookies['session_id'] not in sessions:
            return {"redirect": "/login.html"}
        return None  # Let default handler serve the file
    
    @app.route("/api/messages", methods=["GET"])
    def get_messages(headers, body, request):
        """Get all messages"""
        # Check authentication
        cookies = request.cookies
        if 'session_id' not in cookies or cookies['session_id'] not in sessions:
            return {
                "error": "Unauthorized",
                "status_code": 401
            }
        
        # Get last message ID from query string if present
        last_id = 0
        if '?' in request.path:
            query = request.path.split('?', 1)[1]
            for param in query.split('&'):
                if '=' in param:
                    key, value = param.split('=', 1)
                    if key == 'last_id':
                        try:
                            last_id = int(value)
                        except:
                            pass
        
        # Return messages after last_id
        with lock:
            new_messages = [msg for msg in messages if msg['id'] > last_id]
        
        return {
            "messages": new_messages,
            "status_code": 200
        }
    
    @app.route("/api/messages", methods=["POST"])
    def send_message(headers, body, request):
        """Send a new message"""
        # Check authentication
        cookies = request.cookies
        if 'session_id' not in cookies or cookies['session_id'] not in sessions:
            return {
                "error": "Unauthorized",
                "status_code": 401
            }
        
        username = sessions.get(cookies['session_id'], 'Unknown')
        
        # Get message from JSON data (already parsed in request)
        data = request.json_data if hasattr(request, 'json_data') else {}
        message_text = data.get('message', '').strip()
        
        if not message_text:
            return {
                "error": "Message cannot be empty",
                "status_code": 400
            }
        
        # Create message
        with lock:
            message_id = len(messages) + 1
            message = {
                "id": message_id,
                "username": username,
                "message": message_text,
                "timestamp": time.time()
            }
            messages.append(message)
        
        return {
            "success": True,
            "message": message,
            "status_code": 200
        }
    
    @app.route("/api/logout", methods=["POST"])
    def logout(headers, body, request):
        """Handle logout"""
        cookies = request.cookies
        if 'session_id' in cookies:
            session_id = cookies['session_id']
            with lock:
                if session_id in sessions:
                    del sessions[session_id]
        
        return {
            "redirect": "/login.html",
            "cookies": {
                "session_id": "",
                "username": ""
            }
        }
    
    return app

