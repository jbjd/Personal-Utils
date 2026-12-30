$Repos = @(
    "Personal-Image-Viewer",
    "Personal-Image-Viewer-Rust",
    "Python-Ast-Optimizer",
    "Python-Compile-Tools",
    "Simple-Tcl-Minifier",
    "Python-Testing-Tools",
    "Personal-Utils"
)

Write-Host "This will check for folders of the name $Repos"
Write-Host "It will git clone them if they do not exist, or git reset to main branch otherwise"
Write-Host "Local changes will be discarded, back them up if needed"
$Confirmation = Read-Host "Confirm (Y/N)"

if ($Confirmation.ToLower() -ne "y") {
    Exit 1
}

$Repos | Foreach-Object {
    $FolderExists = Test-Path -Path $_
    if (-not $FolderExists) {
        git clone "https://github.com/jbjd/$_"
    }
    else {
        Set-Location $_
        Write-Host "Fetching $_"
        git fetch -p
        $BranchName = git branch --show-current
        if ($BranchName -ne "main") {
            Write-Error "$_ not on main branch, skipping..."
        }
        else {
            Write-Host "Resetting to main $_"
            git reset --hard origin/main
        }
        Set-Location ..
    }
}
