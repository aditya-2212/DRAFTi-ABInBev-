"""
DRAFT Platform Dashboard Runner
Run the Streamlit dashboard for the DRAFT platform
"""

import subprocess
import sys
import os

def main():
    """Run the Streamlit dashboard"""
    
    # Check if streamlit is installed
    try:
        import streamlit
    except ImportError:
        print("Streamlit not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "streamlit"])
    
    # Change to the frontend directory
    frontend_dir = os.path.join(os.path.dirname(__file__), "app", "frontend")
    
    # Run the dashboard
    dashboard_file = os.path.join(frontend_dir, "dashboard.py")
    
    print("🚀 Starting DRAFT Platform Dashboard...")
    print("📊 Dashboard will be available at: http://localhost:8501")
    print("🔗 API should be running at: http://localhost:8000")
    print("Press Ctrl+C to stop the dashboard")
    
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", dashboard_file,
            "--server.port", "8501",
            "--server.address", "localhost"
        ])
    except KeyboardInterrupt:
        print("\n🛑 Dashboard stopped by user")
    except Exception as e:
        print(f"❌ Error running dashboard: {e}")

if __name__ == "__main__":
    main()
