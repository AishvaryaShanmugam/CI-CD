@echo off
cd /d "%~dp0"

docker info >nul 2>&1
if errorlevel 1 goto nodocker

echo [1/4] Removing old Jenkins container...
docker rm -f jenkins >nul 2>&1

echo [2/4] Building and starting Jenkins. First time takes 3 to 5 minutes...
docker compose -f docker-compose.jenkins.yml up -d --build
if errorlevel 1 goto failed

echo [3/4] Waiting for Jenkins to be ready...
for /l %%i in (1,1,60) do (
  docker logs jenkins 2>&1 | findstr /c:"fully up and running" >nul && goto ready
  timeout /t 5 /nobreak >nul
)
echo Jenkins did not finish starting. Run: docker logs jenkins
goto end

:ready
echo [4/4] Checking Docker inside Jenkins...
docker exec jenkins docker version --format "client {{.Client.Version}} server {{.Server.Version}}"
if errorlevel 1 goto failed
echo.
echo ===== READY =====
echo Open http://localhost:8080
echo Unlock password:
docker exec jenkins sh -c "cat /var/jenkins_home/secrets/initialAdminPassword 2>/dev/null || echo Already set up - log in with your admin user"
goto end

:nodocker
echo Docker Desktop is not running. Open it, wait for Engine running, then run start.bat again.
goto end

:failed
echo Something failed above. Copy the red text and send it.

:end