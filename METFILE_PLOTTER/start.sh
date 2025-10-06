#!/bin/bash
# MetFile Plotter - Flexible Linux Launcher
# Handles dynamic port allocation and network configurations

echo ""
echo "==================================================="
echo " MetFile Plotter - Web Application (Flexible Mode)"
echo "==================================================="
echo ""

# Check if Python exists
if [ ! -f "bin/python" ] && [ ! -f "bin/python3" ]; then
    echo "ERROR: Python not found in bin folder!"
    echo "Please ensure the portable Python environment is set up correctly."
    read -p "Press Enter to exit..."
    exit 1
fi

# Determine Python executable
if [ -f "bin/python3" ]; then
    PYTHON="./bin/python3"
else
    PYTHON="./bin/python"
fi

# Default values
HOST="127.0.0.1"
PORT=""
AUTO_PORT="--auto-port"

# Function to show help
show_help() {
    echo ""
    echo "Usage: ./start_flexible.sh [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  --port PORT      Specify a port number (e.g., --port 8080)"
    echo "  --network        Allow access from other devices on the network"
    echo "  --help           Show this help message"
    echo ""
    echo "Examples:"
    echo "  ./start_flexible.sh                   (Auto-detect port, localhost only)"
    echo "  ./start_flexible.sh --port 8080       (Use port 8080)"
    echo "  ./start_flexible.sh --network         (Allow network access)"
    echo "  ./start_flexible.sh --port 8080 --network"
    echo ""
    exit 0
}

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --port)
            PORT="--port $2"
            AUTO_PORT=""
            shift 2
            ;;
        --network)
            HOST="0.0.0.0"
            shift
            ;;
        --help)
            show_help
            ;;
        *)
            echo "Unknown option: $1"
            show_help
            ;;
    esac
done

echo "Starting Flask server..."
echo "Host: $HOST"
if [ -z "$PORT" ]; then
    echo "Port: Auto-detect"
else
    echo "Port: ${PORT#--port }"
fi
echo ""

# Delete old config file
rm -f server_config.txt

# Start Flask server in background
$PYTHON app_flexible.py --host $HOST $PORT $AUTO_PORT &
SERVER_PID=$!

# Wait for server to start and config file to be created
echo "Waiting for server to initialize..."
counter=0
while [ ! -f server_config.txt ] && [ $counter -lt 10 ]; do
    sleep 1
    counter=$((counter + 1))
done

if [ ! -f server_config.txt ]; then
    echo "ERROR: Server failed to start!"
    echo "Check if the port is already in use."
    kill $SERVER_PID 2>/dev/null
    read -p "Press Enter to exit..."
    exit 1
fi

# Read server configuration
while IFS='=' read -r key value; do
    case $key in
        URL)
            SERVER_URL=$value
            ;;
        PORT)
            SERVER_PORT=$value
            ;;
    esac
done < server_config.txt

echo ""
echo "Server started successfully!"
echo "URL: $SERVER_URL"
echo ""

# Open browser
echo "Opening browser..."
if command -v xdg-open > /dev/null; then
    xdg-open "$SERVER_URL" &
elif command -v gnome-open > /dev/null; then
    gnome-open "$SERVER_URL" &
elif command -v open > /dev/null; then
    open "$SERVER_URL" &
else
    echo "Please open your browser and navigate to: $SERVER_URL"
fi

echo ""
echo "==================================================="
echo " Application is running!"
echo " Server URL: $SERVER_URL"
echo " Server PID: $SERVER_PID"
echo "==================================================="
echo ""
echo "Press CTRL+C to stop the server."
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "Stopping server..."
    kill $SERVER_PID 2>/dev/null
    rm -f server_config.txt
    echo "Server stopped."
    exit 0
}

# Trap CTRL+C and other termination signals
trap cleanup SIGINT SIGTERM

# Wait for server process
wait $SERVER_PID