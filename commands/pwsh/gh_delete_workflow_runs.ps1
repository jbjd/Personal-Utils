$org = "jbjd"
$repo = "Simple-Tcl-Minifier"

$WorkflowIds = gh api repos/$org/$repo/actions/workflows | ConvertFrom-Json -AsHashtable

$WorkflowIds["workflows"] | ForEach-Object {
    $RunIds = gh api repos/$org/$repo/actions/workflows/$($_.id)/runs --paginate | ConvertFrom-Json -AsHashtable

    $CutoffDate = (get-date).AddDays(-30).Date

    $RunIds["workflow_runs"] | Where-Object { $_.created_at -lt $CutoffDate } | ForEach-Object {
        gh api repos/$org/$repo/actions/runs/$($_.id) -X DELETE
    }
}
