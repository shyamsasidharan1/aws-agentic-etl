#!/bin/bash
# Iceberg ETL Launcher - Easy access to both options

clear
echo "🚀 Iceberg ETL Platform Launcher"
echo "================================="
echo ""
echo "Choose your option:"
echo ""
echo "1) 🏠 Local Spark (runs on your Mac)"
echo "2) ☁️  AWS Glue Jobs (runs in AWS cloud)"
echo "3) 🧪 Test Prerequisites" 
echo "4) 📚 Read Documentation"
echo "5) 🔧 Setup Environment"
echo "6) ❌ Exit"
echo ""

read -p "Enter your choice (1-6): " choice

case $choice in
    1)
        echo ""
        echo "🏠 Starting Local Spark Iceberg ETL..."
        echo "======================================"
        
        if [ ! -f "local-spark-iceberg.py" ]; then
            echo "❌ local-spark-iceberg.py not found"
            echo "Run option 5 (Setup Environment) first"
            exit 1
        fi
        
        echo "⚠️  Make sure you've updated the password in local-spark-iceberg.py"
        read -p "Press Enter to continue or Ctrl+C to cancel..."
        
        ./run-local-spark.sh
        ;;
        
    2)
        echo ""
        echo "☁️  Starting AWS Glue Jobs Deployment..."
        echo "======================================="
        
        if [ ! -f "deploy-glue-job.py" ]; then
            echo "❌ deploy-glue-job.py not found"
            echo "Run option 5 (Setup Environment) first"
            exit 1
        fi
        
        echo "⚠️  Make sure you've updated the password in deploy-glue-job.py"
        read -p "Press Enter to continue or Ctrl+C to cancel..."
        
        python3 deploy-glue-job.py
        ;;
        
    3)
        echo ""
        echo "🧪 Testing Prerequisites..."
        echo "=========================="
        python3 test-both-options.py
        ;;
        
    4)
        echo ""
        echo "📚 Opening Documentation..."
        echo "=========================="
        if command -v less >/dev/null; then
            less README-spark-options.md
        else
            cat README-spark-options.md
        fi
        ;;
        
    5)
        echo ""
        echo "🔧 Setting up Environment..."
        echo "============================"
        ./setup-iceberg-options.sh
        ;;
        
    6)
        echo ""
        echo "👋 Goodbye!"
        exit 0
        ;;
        
    *)
        echo ""
        echo "❌ Invalid choice. Please select 1-6."
        exit 1
        ;;
esac

echo ""
echo "✅ Operation complete!"
echo "Run ./iceberg-launcher.sh again to choose another option"