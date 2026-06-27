param(
    [Parameter(Mandatory)]
    [ValidateRange(0, 255)]
    [string]$R,

    [Parameter(Mandatory)]
    [ValidateRange(0, 255)]
    [string]$G,

    [Parameter(Mandatory)]
    [ValidateRange(0, 255)]
    [string]$B
)

$hex = "#{0:X2}{1:X2}{2:X2}" -f [int]$R, [int]$G, [int]$B

Write-Host $hex
Set-Clipboard $hex
