@echo off
setlocal
cd /d "%~dp0hermes_research_worker"
python hermes_worker.py --governed-startup --model-probe %*
endlocal
