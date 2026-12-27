# Deliver this edition on D: without removing, moving or overwriting any previous file.
[CmdletBinding()]
param([ValidateSet("Inspect","Ship","Check")][string]$Phase="Inspect")
$ErrorActionPreference="Stop"
$base=[IO.Path]::GetFullPath($PSScriptRoot)
$homeDir=(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..\BWV578')).Path
if ($base -ne (Join-Path (Split-Path $homeDir -Parent) 'organ_motion\ascension') -or $homeDir -ne (Join-Path (Split-Path (Split-Path $base -Parent) -Parent) 'BWV578')) { throw 'Different project root' }
$manifest=Get-Content -LiteralPath (Join-Path $base 'delivery.json') -Raw -Encoding utf8 | ConvertFrom-Json -AsHashtable
if ($manifest.Count -lt 7540 -or $manifest.Count -gt 7620) { throw 'Incomplete or oversized manifest' }
function Get-ValidatedAssetPath {
    param([string]$Directory,[string]$Child)
    if ([IO.Path]::IsPathRooted($Child) -or $Child.Contains('..') -or $Child.Contains(':') -or $Child.Contains('/')) {throw $Child}
    $file=[IO.Path]::GetFullPath([IO.Path]::Combine($Directory,$Child))
    if (-not $file.StartsWith($Directory+'\',[StringComparison]::OrdinalIgnoreCase)) {throw $file}
    $inspect=$file
    while($inspect -and $inspect.Length -ge $Directory.Length) {
        if ([IO.File]::Exists($inspect) -or [IO.Directory]::Exists($inspect)) {
            if (([IO.File]::GetAttributes($inspect) -band [IO.FileAttributes]::ReparsePoint) -ne 0) {throw "Unexpected link $inspect"}
        }
        $inspect=[IO.Path]::GetDirectoryName($inspect)
    }
    return $file
}
function Confirm-DeliveredFile {
    param([string]$Path, $Data)
    if (-not [IO.File]::Exists($Path)) {throw "Missing $Path"}
    if (([IO.FileInfo]$Path).Length -ne [long]$Data.bytes) {throw "Length mismatch $Path"}
    $fd=[IO.File]::OpenRead($Path)
    try { $hash=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($fd)) }
    finally { $fd.Dispose() }
    if ($hash -ne $Data.sha256) {throw "Checksum mismatch $Path"}
}
$batch=[Collections.Generic.List[object]]::new()
$destinations=[Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
$total=0L
$needed=0L
$frameCount=0
$shotNumbers=[Collections.Generic.HashSet[int]]::new()
$index=0
foreach($rel in $manifest.Keys) {
    $data=$manifest[$rel]
    $p=Get-ValidatedAssetPath $base $data.src
    $dest=Get-ValidatedAssetPath $homeDir $rel
    if (-not $destinations.Add($dest)) {throw "Duplicate path $rel"}
    if ($rel -notmatch '^(素材\\教堂运镜版\\|脚本\\教堂运镜版\\|渲染\\BWV578_教堂运镜版\.mp4$|工程\\BWV578_教堂运镜版\.blend$|教堂运镜版说明\.txt$|打开教堂运镜版\.cmd$)') {throw "Outside release $rel"}
    if ($rel -match '^素材\\教堂运镜版\\frames\\') {
        if ($data.src -notmatch '^frames\\S(0[1-9]|[1-3][0-9]|40)\\(\d{4})\.png$') {throw "Invalid source $p"}
        if ($rel -ne ('素材\教堂运镜版\'+$data.src)) {throw $rel}
        if ([int]$Matches[2] -lt 1 -or [int]$Matches[2] -gt 7266) {throw $rel}
        [void]$shotNumbers.Add([int]$Matches[1])
        $frameCount+=1
    } elseif ($rel -notmatch '\.(py|txt|cmd|blend|wav|mid|mp4|json|pdf|png)$') {throw $rel}
    if ([IO.Path]::GetFileName($dest) -ne [IO.Path]::GetFileName($p)) {throw $rel}
    if ($data.sha256 -notmatch '^[a-f0-9]{64}$' -or [long]$data.bytes -lt 1) {throw $p}
    $total+=[long]$data.bytes
    if ([IO.File]::Exists($dest)) {
        Confirm-DeliveredFile $dest $data
    } else {
        if ($Phase -eq 'Check') {throw "Not delivered $dest"}
        if (-not [IO.File]::Exists($p) -or ([IO.FileInfo]$p).Length -ne $data.bytes) {throw "Incomplete $p"}
        $needed+=[long]$data.bytes
        $batch.Add([PSCustomObject]@{Source=$p;Destination=$dest;Info=$data})
    }
    $index+=1
    if (($index % 1000) -eq 0) {Write-Output "Reviewed $index files"}
}
if ($frameCount -ne 7512 -or $shotNumbers.Count -ne 40) {throw 'Unexpected frame count'}
foreach($asset in '工程\BWV578_教堂运镜版.blend','渲染\BWV578_教堂运镜版.mp4','打开教堂运镜版.cmd','教堂运镜版说明.txt') {
    if (-not $manifest.Contains($asset)) {throw $asset}
}
if ($Phase -eq 'Ship') {
    if ([IO.DriveInfo]::new('D').AvailableFreeSpace -lt ($needed+5000000000L)) {throw 'Insufficient space on D'}
    $copied=0
    foreach($item in ($batch | Sort-Object -Property @{Expression={switch ([IO.Path]::GetExtension($_.Destination)) {'.mp4' {0} '.cmd' {5} '.blend' {4} default {1}}}})) {
        [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($item.Destination))
        [IO.File]::Copy($item.Source,$item.Destination,$false)
        Confirm-DeliveredFile $item.Destination $item.Info
        $copied+=1
        if (($copied % 500) -eq 0 -or $item.Destination -match '\.(mp4|cmd|blend)$') {Write-Output "Copied and verified $copied of $($batch.Count), most recently $($item.Destination)"}
    }
}
Write-Output "$Phase OK. $index assets, $frameCount source frames, $total bytes, $($batch.Count) assets in this transfer."
