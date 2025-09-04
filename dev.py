#!/usr/bin/env python3
"""
Development and testing script for Carbon Footprint Optimizer.

This script provides convenient commands for development, testing, and demonstration.
"""

import sys
import os
import subprocess
import argparse
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def run_server():
    """Start the development server."""
    print("🚀 Starting Carbon Footprint Optimizer server...")
    print("📊 Web Interface: http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/api/docs")
    print("\nPress Ctrl+C to stop the server\n")
    
    try:
        subprocess.run([
            "uv", "run", "uvicorn", 
            "carbon_footprint_optimizer.api.main:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload"
        ], cwd=project_root)
    except KeyboardInterrupt:
        print("\n🛑 Server stopped.")


def run_tests():
    """Run the test suite."""
    print("🧪 Running test suite...")
    
    result = subprocess.run([
        "uv", "run", "pytest", "tests/", 
        "-v", "--cov=carbon_footprint_optimizer", 
        "--cov-report=html", "--cov-report=term-missing"
    ], cwd=project_root)
    
    if result.returncode == 0:
        print("\n✅ All tests passed!")
        print("📊 Coverage report: htmlcov/index.html")
    else:
        print("\n❌ Some tests failed.")
        sys.exit(1)


def lint_code():
    """Run code linting and formatting."""
    print("🔍 Running code quality checks...")
    
    # Format with black
    print("📝 Formatting code with black...")
    subprocess.run(["uv", "run", "black", "."], cwd=project_root)
    
    # Sort imports with isort
    print("📋 Sorting imports with isort...")
    subprocess.run(["uv", "run", "isort", "."], cwd=project_root)
    
    # Lint with ruff
    print("🔍 Linting with ruff...")
    result = subprocess.run(["uv", "run", "ruff", "check", "."], cwd=project_root)
    
    # Type check with mypy
    print("🏷️  Type checking with mypy...")
    subprocess.run([
        "uv", "run", "mypy", "carbon_footprint_optimizer", 
        "--ignore-missing-imports"
    ], cwd=project_root)
    
    if result.returncode == 0:
        print("\n✅ Code quality checks passed!")
    else:
        print("\n⚠️  Some issues found. Please fix them.")


def create_demo_data():
    """Create demonstration data."""
    print("🎭 Creating demonstration data...")
    
    try:
        from data.example_scenarios import create_demo_database
        users = create_demo_database()
        print(f"\n✅ Created {len(users)} demo users successfully!")
        print("\n🎯 You can now:")
        print("   1. Visit http://localhost:8000 to see the web interface")
        print("   2. Use the API at http://localhost:8000/api/docs")
        print("   3. Test with these demo user IDs:")
        for user_id in users[:3]:  # Show first 3
            print(f"      - {user_id}")
    except Exception as e:
        print(f"❌ Error creating demo data: {e}")
        sys.exit(1)


def calculate_example():
    """Calculate carbon footprint for an example user."""
    print("🧮 Calculating example carbon footprint...")
    
    try:
        from carbon_footprint_optimizer.core.calculator import CarbonFootprintCalculator
        from carbon_footprint_optimizer.core.recommendation_engine import RecommendationEngine
        from data.example_scenarios import ExampleScenarios
        
        # Get example scenario
        scenario = ExampleScenarios.get_urban_professional()
        
        # Calculate footprint
        calculator = CarbonFootprintCalculator("US")
        summary = calculator.calculate_footprint(scenario["footprint"])
        
        # Generate recommendations
        engine = RecommendationEngine("US")
        optimization = engine.generate_recommendations(summary)
        
        print(f"\n📊 Results for {scenario['profile'].name}:")
        print(f"   Total annual footprint: {summary.total_co2_tons:.2f} tons CO2e")
        print(f"   Daily average: {summary.daily_average_kg:.1f} kg CO2e")
        
        print(f"\n🏆 Top recommendations:")
        for i, rec in enumerate(optimization.recommendations[:3], 1):
            print(f"   {i}. {rec.action}")
            print(f"      Impact: {rec.potential_reduction_kg_year:.0f} kg CO2e/year")
            print(f"      Difficulty: {rec.difficulty_level}/5")
        
        print(f"\n🎯 Potential reduction: {optimization.total_potential_reduction_percentage:.1f}%")
        
    except Exception as e:
        print(f"❌ Error calculating example: {e}")
        sys.exit(1)


def install_deps():
    """Install all dependencies."""
    print("📦 Installing dependencies...")
    
    subprocess.run(["uv", "sync", "--all-extras"], cwd=project_root)
    print("✅ Dependencies installed!")


def build_docker():
    """Build Docker image."""
    print("🐳 Building Docker image...")
    
    result = subprocess.run([
        "docker", "build", "-t", "carbon-footprint-optimizer", "."
    ], cwd=project_root)
    
    if result.returncode == 0:
        print("\n✅ Docker image built successfully!")
        print("🚀 Run with: docker run -p 8000:8000 carbon-footprint-optimizer")
    else:
        print("\n❌ Docker build failed.")
        sys.exit(1)


def main():
    """Main CLI interface."""
    parser = argparse.ArgumentParser(
        description="Carbon Footprint Optimizer - Development & Testing CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python dev.py serve          # Start development server
  python dev.py test           # Run test suite
  python dev.py lint           # Check code quality
  python dev.py demo           # Create demo data
  python dev.py example        # Calculate example footprint
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Server command
    subparsers.add_parser('serve', help='Start development server')
    subparsers.add_parser('server', help='Start development server (alias)')
    
    # Testing commands
    subparsers.add_parser('test', help='Run test suite')
    subparsers.add_parser('lint', help='Run code quality checks')
    
    # Demo commands
    subparsers.add_parser('demo', help='Create demonstration data')
    subparsers.add_parser('example', help='Calculate example carbon footprint')
    
    # Development commands
    subparsers.add_parser('install', help='Install dependencies')
    subparsers.add_parser('docker', help='Build Docker image')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    print("🌱 Carbon Footprint Optimizer - Development CLI\n")
    
    # Execute command
    if args.command in ['serve', 'server']:
        run_server()
    elif args.command == 'test':
        run_tests()
    elif args.command == 'lint':
        lint_code()
    elif args.command == 'demo':
        create_demo_data()
    elif args.command == 'example':
        calculate_example()
    elif args.command == 'install':
        install_deps()
    elif args.command == 'docker':
        build_docker()
    else:
        print(f"❌ Unknown command: {args.command}")
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()