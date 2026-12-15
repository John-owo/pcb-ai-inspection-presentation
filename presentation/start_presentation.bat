@echo off
rem Starts the offline presentation server and opens the deck in the default browser.
rem The -ExecutionPolicy Bypass flag applies only to this one PowerShell process (no system setting is changed).
title PCB AI Inspection - presentation server
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0serve.ps1" %*
if errorlevel 1 pause
