# Copy the new release into the existing D-drive project without replacing any earlier file.
# The sequence of new keyboard renders can be transferred in place on the same volume.
[CmdletBinding()]
param([ValidateSet("Inspect","Ship","Check")][string] $Phase="Inspect")
$ErrorActionPreference="Stop"
$base=[IO.Path]::GetFullPath($PSScriptRoot)
$homeDir=(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..\BWV578')).Path
if ($base -ne (Join-Path (Split-Path $homeDir -Parent) 'organ_motion\integral') -or $homeDir -ne (Join-Path (Split-Path (Split-Path $base -Parent) -Parent) 'BWV578')) { throw "Project root mismatch" }
$manifest=Get-Content -LiteralPath (Join-Path $base 'delivery.json') -Encoding utf8 -Raw | ConvertFrom-Json -AsHashtable
if ($manifest.Count -lt 4800) {throw "Incomplete manifest"}
function Confirm-ProjectLocation {
    param([string]$DirName,[string]$ChildName)
    if ([IO.Path]::IsPathRooted($ChildName) -or $ChildName.Contains('..') -or $ChildName.Contains(':')) { throw "Not relative" }
    $candidate=[IO.Path]::GetFullPath([IO.Path]::Combine($DirName,$ChildName))
    if (-not $candidate.StartsWith($DirName + '\',[StringComparison]::OrdinalIgnoreCase)) {throw $candidate}
    $p=$candidate
    while ($p -and $p.Length -ge $DirName.Length) {
        if ([IO.File]::Exists($p) -or [IO.Directory]::Exists($p)) {
            if (([IO.File]::GetAttributes($p) -band [IO.FileAttributes]::ReparsePoint) -ne 0) {throw "Unexpected link $p"}
        }
        $p=[IO.Path]::GetDirectoryName($p)
    }
    return $candidate
}
function Confirm-AssetBytes {
    param([string]$PathName, $Info)
    if (-not [IO.File]::Exists($PathName)) {throw "File missing $PathName"}
    if (([IO.FileInfo]$PathName).Length -ne $Info.bytes) {throw "Size mismatch $PathName"}
    $stream=[IO.File]::OpenRead($PathName)
    try {$hex=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($stream))}
    finally {$stream.Dispose()}
    if ($hex -ne $Info.sha256) {throw "Checksum mismatch $PathName"}
}
$sourceFrames=Confirm-ProjectLocation $base 'manuals'
$finalFrames=Confirm-ProjectLocation $homeDir '素材\教堂完整版\manuals'
$frameSet=[Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
$staged=[Collections.Generic.List[object]]::new()
$expected=0L
$index=0
foreach ($destName in $manifest.Keys) {
    $data=$manifest[$destName]
    $src=Confirm-ProjectLocation $base $data.src
    $dst=Confirm-ProjectLocation $homeDir $destName
    $expected+=[long]$data.bytes
    if ($destName -notmatch '^(素材\\教堂完整版\\|脚本\\教堂完整版\\|渲染\\BWV578_教堂完整版\.mp4$|工程\\BWV578_教堂完整版\.blend$|打开教堂完整版\.cmd$|教堂完整版说明\.txt$)') {throw "Outside release $dst"}
    if ($src.StartsWith($sourceFrames+'\',[StringComparison]::OrdinalIgnoreCase)) {
        if ($data.src -notmatch '^manuals\\K_\d{4}\.png$' -or $dst -ne (Join-Path $finalFrames ([IO.Path]::GetFileName($src)))) {throw $src}
        if (-not $frameSet.Add($src)) {throw "Duplicate $src"}
    }
    if ([IO.File]::Exists($dst)) {Confirm-AssetBytes $dst $data}
    else {
        if ($Phase -eq 'Check') {throw "Not delivered $dst"}
        if (-not [IO.File]::Exists($src) -or ([IO.FileInfo]$src).Length -ne $data.bytes) {throw "Input missing or incomplete $src"}
        if ([IO.Path]::GetDirectoryName($src) -ne $sourceFrames) {
            $staged.Add([PSCustomObject]@{Source=$src; Destination=$dst; Info=$data})
        }
    }
    $index+=1
    if (($index % 1000) -eq 0) {Write-Output "Reviewed $index files"}
}
if ($frameSet.Count -ne 4777) {throw "Unexpected frame count"}
if ([IO.Directory]::Exists($finalFrames)) {
    if ([IO.Directory]::GetFiles($finalFrames).Length -ne $frameSet.Count) {throw "Unexpected number of existing frames"}
}
else {
    if (-not [IO.Directory]::Exists($sourceFrames)) {throw "No rendered sequences"}
    $actual=[IO.Directory]::GetFileSystemEntries($sourceFrames)
    if ($actual.Length -ne $frameSet.Count) {throw "Unexpected frame folder entries"}
    foreach ($name in $actual) {if (-not $frameSet.Contains($name)) {throw "Unlisted asset $name"}}
    if ($Phase -eq 'Ship') {
        if ($sourceFrames -ne (Join-Path $base 'manuals') -or $finalFrames -ne (Join-Path $homeDir '素材\教堂完整版\manuals')) {throw "Sequence location mismatch"}
        if (-not [IO.Directory]::Exists([IO.Path]::GetDirectoryName($finalFrames))) {throw "No final media root"}
        if (Test-Path -LiteralPath $finalFrames) {throw "Target appeared during packaging"}
        Move-Item -LiteralPath $sourceFrames -Destination $finalFrames
        Write-Output 'Transferred rendered key sequence to the final project'
    }
}
if ($Phase -eq 'Ship') {
    foreach ($item in ($staged | Sort-Object -Property @{Expression={switch ([IO.Path]::GetExtension($_.Destination)) {'.cmd' {4} '.blend' {3} '.mp4' {2} default {1}}}})) {
        [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($item.Destination))
        [IO.File]::Copy($item.Source,$item.Destination,$false)
        Confirm-AssetBytes $item.Destination $item.Info
    }
}
Write-Output "$Phase OK. $index assets, $expected bytes, $($staged.Count) files prepared for copy, 4777 keyboard frames in one sequence."
