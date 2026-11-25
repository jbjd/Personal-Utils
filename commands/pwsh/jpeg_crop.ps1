param(
    [Parameter(Mandatory)]
    [ValidatePattern('^[0-9]+x[0-9]+\+[0-9]+\+[0-9]+$')]
    [string]$Dimensions,

    [Parameter(Mandatory)]
    [ValidatePattern('^[^\/\\]+\.(jpg|jpeg|jpe|jif|jfif|jfi)$')]
    [string]$Path
)

$OutPath = "$($Path -replace '.(jpg|jpeg|jpe|jif|jfif|jfi)$', '')-cropped.jpg"

if (Test-Path -Path $OutPath) {
    Write-Host "$OutPath exists, overwrite? Press 'Y' to continue..."
    while ((Read-Host).ToLower() -ne 'y') {}
}

jpegtran -crop $Dimensions $Path > $OutPath

if ($LASTEXITCODE -ne 0) {
    Write-Error "jpegtran failed"
    Remove-Item -Path $OutPath
}
else {
    Write-Host "Wrote result to $OutPath"
}
