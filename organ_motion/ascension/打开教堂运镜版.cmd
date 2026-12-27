@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
set "TEMP=%~dp0临时文件"
set "TMP=%TEMP%"
set "TMPDIR=%TEMP%"
set "BLENDER_USER_RESOURCES=%~dp0缓存\Blender_5.3"
set "BLENDER_USER_CONFIG=%BLENDER_USER_RESOURCES%\config"
set "PYTHONDONTWRITEBYTECODE=1"
set "CUDA_CACHE_PATH=%~dp0缓存\cuda"
set "OPTIX_CACHE_PATH=%~dp0缓存\optix"
if not exist "%TEMP%" mkdir "%TEMP%"
if not exist "%BLENDER_USER_CONFIG%" mkdir "%BLENDER_USER_CONFIG%"
if not exist "D:\Blender\blender.exe" goto missing
if not exist "%~dp0工程\BWV578_教堂运镜版.blend" goto missing
start "" "D:\Blender\blender.exe" "%~dp0工程\BWV578_教堂运镜版.blend" --python "%~dp0脚本\session.py"
exit /b 0
:missing
echo 请检查 D:\Blender\blender.exe 和本目录下的 工程\BWV578_教堂运镜版.blend 是否存在。
pause
exit /b 1
