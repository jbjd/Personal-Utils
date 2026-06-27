param(
    [Parameter(Mandatory)]
    [ValidatePattern('^#[a-fA-F\d]{6}$')]
    [string]$Hex
)

$R = [System.Convert]::ToInt32($Hex.Substring(1, 2), 16)
$G = [System.Convert]::ToInt32($Hex.Substring(3, 2), 16)
$B = [System.Convert]::ToInt32($Hex.Substring(5, 2), 16)
$RGB = "{0} {1} {2}" -f $R, $G, $B

Write-Host $RGB
Set-Clipboard $RGB
