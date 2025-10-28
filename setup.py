#!/usr/bin/env python3
"""
Setup script for AI Answer Sheet Evaluator
"""

import os
import sys
import subprocess
import shutil

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True

def create_virtual_environment():
    """Create virtual environment"""
    print("🔧 Creating virtual environment...")
    try:
        subprocess.run([sys.executable, "-m", "venv", "venv"], check=True)
        print("✅ Virtual environment created")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to create virtual environment")
        return False

def get_pip_command():
    """Get the correct pip command for the platform"""
    if os.name == 'nt':  # Windows
        return os.path.join("venv", "Scripts", "pip")
    else:  # Unix/Linux/macOS
        return os.path.join("venv", "bin", "pip")

def install_requirements():
    """Install Python requirements"""
    print("📦 Installing requirements...")
    pip_cmd = get_pip_command()
    
    try:
        # Try to upgrade pip, but don't fail if it doesn't work (common on Windows)
        print("🔄 Attempting to upgrade pip...")
        try:
            subprocess.run([pip_cmd, "install", "--upgrade", "pip"], check=True, timeout=30)
            print("✅ Pip upgraded successfully")
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            print("⚠️  Pip upgrade failed (this is common on Windows), continuing with installation...")
        
        # Install requirements
        print("🔄 Installing project requirements...")
        subprocess.run([pip_cmd, "install", "-r", "requirements.txt"], check=True)
        print("✅ Requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install requirements: {e}")
        print("💡 Try running as administrator or install manually:")
        print(f"   {pip_cmd} install -r requirements.txt")
        return False

def setup_environment_file():
    """Setup .env file from template"""
    if not os.path.exists('.env'):
        if os.path.exists('.env.example'):
            shutil.copy('.env.example', '.env')
            print("✅ Created .env file from template")
            print("⚠️  Please edit .env file and add your GEMINI_API_KEY")
        else:
            # Create basic .env file
            with open('.env', 'w') as f:
                f.write("GEMINI_API_KEY=your_gemini_api_key_here\n")
                f.write("FLASK_ENV=development\n")
                f.write("FLASK_DEBUG=True\n")
            print("✅ Created basic .env file")
            print("⚠️  Please edit .env file and add your GEMINI_API_KEY")
    else:
        print("✅ .env file already exists")

def create_directories():
    """Create necessary directories"""
    directories = ['uploads', 'logs']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    print("✅ Created necessary directories")

def print_next_steps():
    """Print next steps for the user"""
    print("\n" + "="*60)
    print("🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Edit the .env file and add your Gemini API key:")
    print("   - Visit: https://makersuite.google.com/app/apikey")
    print("   - Create a new API key")
    print("   - Add it to GEMINI_API_KEY in .env file")
    print("\n2. Activate the virtual environment:")
    if os.name == 'nt':  # Windows
        print("   venv\\Scripts\\activate")
    else:  # Unix/Linux/macOS
        print("   source venv/bin/activate")
    print("\n3. Run the application:")
    print("   python run.py")
    print("\n4. Open your browser and go to:")
    print("   http://localhost:5000")
    print("\n" + "="*60)

def main():
    """Main setup function"""
    print("🚀 AI Answer Sheet Evaluator Setup")
    print("="*40)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create virtual environment
    if not os.path.exists('venv'):
        if not create_virtual_environment():
            sys.exit(1)
    else:
        print("✅ Virtual environment already exists")
    
    # Install requirements
    if not install_requirements():
        sys.exit(1)
    
    # Setup environment file
    setup_environment_file()
    
    # Create directories
    create_directories()
    
    # Print next steps
    print_next_steps()

if __name__ == '__main__':
    main()