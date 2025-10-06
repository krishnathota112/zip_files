@echo off
REM MetFile Plotter - Flexible Windows Launcher
REM Handles dynamic port allocation and network configurations

echo.
echo ===================================================
echo  MetFile Plotter - Web Application (Flexible Mode)
echo ===================================================
echo.

REM Check if Python exists
if not exist "Scripts\python.exe" (
    echo ERROR: Python not found in Scripts folder!
    echo Please ensure the portable Python environment is set up correctly.
    pause
    exit /b 1
)

REM Check for command line arguments
set HOST=127.0.0.1
set PORT=
set AUTO_PORT=--auto-port

REM Parse command line arguments
:parse_args
if "%~1"=="" goto start_server
if /i "%~1"=="--port" (
    set PORT=--port %~2
    set AUTO_PORT=
    shift
    shift
    goto parse_args
)
if /i "%~1"=="--network" (
    set HOST=0.0.0.0
    shift
    goto parse_args
)
if /i "%~1"=="--help" (
    goto show_help
)
shift
goto parse_args

:show_help
echo.
echo Usage: start_flexible.bat [OPTIONS]
echo.
echo Options:
echo   --port PORT      Specify a port number (e.g., --port 8080)
echo   --network        Allow access from other devices on the network
echo   --help           Show this help message
echo.
echo Examples:
echo   start_flexible.bat                   (Auto-detect port, localhost only)
echo   start_flexible.bat --port 8080       (Use port 8080)
echo   start_flexible.bat --network         (Allow network access)
echo   start_flexible.bat --port 8080 --network
echo.
pause
exit /b 0

:start_server
echo Starting Flask server...
echo Host: %HOST%
if "%PORT%"=="" (
    echo Port: Auto-detect
) else (
    echo Port: %PORT:~7%
)
echo.

REM Delete old config file
if exist server_config.txt del server_config.txt

REM Start Flask server
start /B Scripts\python.exe app_flexible.py --host %HOST% %PORT% %AUTO_PORT%

REM Wait for server to start and config file to be created
echo Waiting for server to initialize...
set /a counter=0
:wait_loop
timeout /t 1 /nobreak >nul
if exist server_config.txt goto read_config
set /a counter+=1
if %counter% LSS 10 goto wait_loop

echo ERROR: Server failed to start!
echo Check if the port is already in use.
pause
exit /b 1

:read_config
REM Read server configuration
for /f "tokens=1,2 delims==" %%a in (server_config.txt) do (
    if "%%a"=="URL" set SERVER_URL=%%b
    if "%%a"=="PORT" set SERVER_PORT=%%b
)

echo.
echo Server started successfully!
echo URL: %SERVER_URL%
echo.

REM Open browser
echo Opening browser...
start %SERVER_URL%

echo.
echo ===================================================
echo  Application is running!
echo  Server URL: %SERVER_URL%
echo ===================================================
echo.
echo Keep this window open to keep the server running.
echo Press CTRL+C to stop the server.
echo.

REM Keep window open
pause