#!/usr/bin/python3
import sys
import os

# Ensuring we can find 'core' if run from this dir
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.app import App

if __name__ == "__main__":
    app = App()
    app.run()
