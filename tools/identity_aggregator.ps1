# Identity and Protocol Aggregator
# This script aggregates identity and protocol files for all agents to provide a consolidated view of agent personalities and rules.

$searchPatterns = @("identity.md", "protocol.md", "*_identity.md")
$agentsDir = "agents"

if (-not (Test-Path $agentsDir)) {
    Write-Error "Agents directory not found: $agentsDir"
    exit 1
}

$foundFiles = @()
foreach ($pattern in $searchPatterns) {
    $foundFiles += Get-ChildItem -Path $agentsDir -Filter $pattern -Recurse
}

if ($foundFiles.Count -eq 0) {
    Write-Host "No identity or protocol files found."
    exit 0
}

foreach ($file in $foundFiles) {
    Write-Host "`n================================================================================"
    Write-Host "FILE: $($file.FullName)"
    Write-Host "================================================================================"
    Get-Content $file.FullName
    Write-Host "`n--------------------------------------------------------------------------------"
}
