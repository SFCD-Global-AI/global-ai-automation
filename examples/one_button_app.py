"""Start the one-button local app. Run: python examples/one_button_app.py
Then open http://127.0.0.1:8765/ — localhost only, nothing leaves the PC."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
import automation_app

if __name__ == "__main__":
    automation_app.serve()
