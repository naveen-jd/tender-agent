#!/usr/bin/env python3
"""
Basic functionality test for Tender Researcher Agent
"""

import os
import sys

def test_project_structure():
    """Test that all required files and directories exist."""

    print("Testing Tender Researcher Agent Project Structure...")

    # Check main directories
    required_dirs = ['src', 'templates', 'static', 'tests']
    for dir_name in required_dirs:
        if os.path.isdir(dir_name):
            print(f"✓ Directory '{dir_name}' exists")
        else:
            print(f"✗ Directory '{dir_name}' missing")
            return False

    # Check main source files
    required_files = [
        'src/__init__.py',
        'src/models.py',
        'src/tender_researcher_agent.py',
        'src/analyzer_agent.py',
        'src/tn_tenders_scraper.py',
        'src/pdf_processor.py',
        'src/api.py',
        'src/tender_sources.json',
        'requirements.txt',
        'Dockerfile',
        'docker-compose.yml',
        'README.md'
    ]

    for file_path in required_files:
        if os.path.isfile(file_path):
            print(f"✓ File '{file_path}' exists")
        else:
            print(f"✗ File '{file_path}' missing")
            return False

    # Check template files
    template_files = ['templates/index.html', 'templates/search.html']
    for file_path in template_files:
        if os.path.isfile(file_path):
            print(f"✓ Template '{file_path}' exists")
        else:
            print(f"✗ Template '{file_path}' missing")
            return False

    return True


def test_imports():
    """Test that the Python modules can be imported (without dependencies)."""

    print("\nTesting Python Module Imports...")

    # Add src to path
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

    try:
        # Test basic imports (these should work without external dependencies)
        import ast
        import json

        # Check that source files are valid Python
        python_files = [
            'src/models.py',
            'src/tender_researcher_agent.py',
            'src/analyzer_agent.py',
            'src/tn_tenders_scraper.py',
            'src/pdf_processor.py',
            'src/api.py'
        ]

        for file_path in python_files:
            try:
                with open(file_path, 'r') as f:
                    source_code = f.read()

                # Parse the file to check syntax
                ast.parse(source_code)
                print(f"✓ '{file_path}' has valid Python syntax")

            except SyntaxError as e:
                print(f"✗ '{file_path}' has syntax error: {e}")
                return False
            except Exception as e:
                print(f"✗ Error reading '{file_path}': {e}")
                return False

        # Check JSON files
        json_files = ['src/tender_sources.json']
        for file_path in json_files:
            try:
                with open(file_path, 'r') as f:
                    json.load(f)
                print(f"✓ '{file_path}' has valid JSON syntax")
            except Exception as e:
                print(f"✗ '{file_path}' has invalid JSON: {e}")
                return False

        return True

    except Exception as e:
        print(f"✗ Import test failed: {e}")
        return False


def main():
    """Run all tests."""

    print("=" * 60)
    print("Tender Researcher Agent - Basic Validation Tests")
    print("=" * 60)

    # Test project structure
    structure_ok = test_project_structure()

    # Test imports and syntax
    imports_ok = test_imports()

    print("\n" + "=" * 60)

    if structure_ok and imports_ok:
        print("🎉 All validation tests passed!")
        print("\nProject structure and syntax are correct.")
        print("\nNext steps to run the agent:")
        print("1. Create a virtual environment: python3 -m venv venv")
        print("2. Activate it: source venv/bin/activate")
        print("3. Install dependencies: pip install -r requirements.txt")
        print("4. Install Playwright: playwright install")
        print("5. Run the API server: python -m src.api")
        print("6. Visit the web interface: http://localhost:8000/ui")
        print("\nOr use Docker:")
        print("1. docker-compose up --build")
        return 0
    else:
        print("❌ Some validation tests failed!")
        print("Please check the errors above and fix them before running the agent.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
