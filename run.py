#!/usr/bin/env python3
"""
Simple run script for the AI Answer Sheet Evaluator
"""

import os
import sys
from app import app
from config import config

def main():
    """Main entry point"""
    # Get environment
    env = os.environ.get('FLASK_ENV', 'development')
    
    # Load configuration
    app_config = config.get(env, config['default'])
    
    try:
        # Initialize app with config
        app_config.init_app(app)
        
        print("🚀 Starting AI Answer Sheet Evaluator...")
        print(f"📊 Environment: {env}")
        print(f"🌐 URL: http://localhost:5000")
        print("📝 Upload answer sheets to get started!")
        print("\n" + "="*50)
        
        # Run the app
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=app_config.DEBUG
        )
        
    except ValueError as e:
        print(f"❌ Configuration Error: {e}")
        print("💡 Make sure to set your GEMINI_API_KEY in the .env file")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()