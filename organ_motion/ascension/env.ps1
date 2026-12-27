$ErrorActionPreference="Stop"
Set-Location -LiteralPath $PSScriptRoot
foreach($dir in 'temp','cache','cache\Blender','cache\Blender\config','cache\cuda','cache\optix','proof','logs','frames','qa'){
    [void][IO.Directory]::CreateDirectory((Join-Path $PSScriptRoot $dir))
}
$env:TEMP=Join-Path $PSScriptRoot 'temp'
$env:TMP=$env:TEMP
$env:TMPDIR=$env:TEMP
$env:BLENDER_USER_RESOURCES=Join-Path $PSScriptRoot 'cache\Blender'
$env:BLENDER_USER_CONFIG=Join-Path $PSScriptRoot 'cache\Blender\config'
$env:CUDA_CACHE_PATH=Join-Path $PSScriptRoot 'cache\cuda'
$env:OPTIX_CACHE_PATH=Join-Path $PSScriptRoot 'cache\optix'
$env:PYTHONDONTWRITEBYTECODE=1
$env:PYTHONUTF8=1
$env:PYTHONIOENCODING='utf-8'
$env:OPENBLAS_NUM_THREADS='2'
$py=(Join-Path $PSScriptRoot '..\..\.venv\Scripts\python.exe')
$blender='D:\Blender\blender.exe'
$original=(Join-Path $PSScriptRoot '..\integral\Stage.blend')
$edition=(Join-Path $PSScriptRoot '..\..\BWV578')
