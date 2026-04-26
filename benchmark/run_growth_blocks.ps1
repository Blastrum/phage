param(
    [Parameter(Mandatory = $true)]
    [string]$RunId,

    [int]$StartBlock = 2,
    [int]$EndBlock = 5
)

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$runDir = Join-Path $repoRoot "results\runs\$RunId"
$logDir = Join-Path $runDir "orchestrator"
New-Item -ItemType Directory -Force -Path $logDir | Out-Null

Remove-Item Env:ANTHROPIC_API_KEY -ErrorAction SilentlyContinue

for ($block = $StartBlock; $block -le $EndBlock; $block++) {
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $logFile = Join-Path $logDir ("block-{0:D2}.log" -f $block)
    "[$timestamp] START block $block" | Tee-Object -FilePath $logFile -Append

    Push-Location $repoRoot
    try {
        & python "benchmark\run_growth.py" "--run-id" $RunId "--block" $block 2>&1 |
            Tee-Object -FilePath $logFile -Append
        if ($LASTEXITCODE -ne 0) {
            throw "run_growth.py failed on block $block with exit code $LASTEXITCODE"
        }
    }
    finally {
        Pop-Location
    }

    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    "[$timestamp] DONE block $block" | Tee-Object -FilePath $logFile -Append
}
