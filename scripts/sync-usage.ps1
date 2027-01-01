param(
    [string]$Remote = "origin",
    [string]$Branch = "",
    [string]$Device = "",
    [switch]$NoPush,
    [switch]$DryRun,
    [switch]$Quiet
)

$ErrorActionPreference = "Stop"
$RootDir = Split-Path -Parent $PSScriptRoot

function Write-Info {
    param([string]$Message)
    if (-not $Quiet) {
        Write-Host $Message
    }
}

function Invoke-GitLines {
    param([string[]]$GitArgs)
    $PrevPref = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try {
        $Output = @(& git -C $RootDir @GitArgs)
        $Code = $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $PrevPref
    }
    if ($Code -ne 0) {
        throw "git $($GitArgs -join ' ') failed (exit $Code)."
    }
    return @(
        $Output |
            Where-Object { $null -ne $_ -and $_.ToString().Trim() -ne "" } |
            ForEach-Object { $_.ToString().Trim() }
    )
}

function Invoke-GitScalar {
    param([string[]]$GitArgs)
    $Lines = @(Invoke-GitLines -GitArgs $GitArgs)
    if ($Lines.Count -eq 0) {
        return ""
    }
    return [string]$Lines[0]
}

function Invoke-GitRun {
    param(
        [string[]]$GitArgs,
        [switch]$AllowNonZero
    )
    $PrevPref = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try {
        if ($Quiet) {
            & git -C $RootDir @GitArgs *> $null
            $Code = $LASTEXITCODE
        } else {
            $Output = & git -C $RootDir @GitArgs
            $Code = $LASTEXITCODE
            if ($null -ne $Output) {
                $Output | Out-Host
            }
        }
    } finally {
        $ErrorActionPreference = $PrevPref
    }
    if (-not $AllowNonZero -and $Code -ne 0) {
        throw "git $($GitArgs -join ' ') failed (exit $Code)."
    }
    return [int]$Code
}

$TargetBranch = $Branch.Trim()
if (-not $TargetBranch) {
    $TargetBranch = Invoke-GitScalar -GitArgs @("rev-parse", "--abbrev-ref", "HEAD")
    if (-not $TargetBranch -or $TargetBranch -eq "HEAD") {
        throw "Detached HEAD detected. Pass -Branch explicitly or checkout a branch first."
    }
}

$StagedAll = @(Invoke-GitLines -GitArgs @("diff", "--cached", "--name-only"))
$UnrelatedStaged = @($StagedAll | Where-Object { $_ -notmatch '^usage/[^/]+\.jsonl$' })
if ($UnrelatedStaged.Count -gt 0) {
    throw ("Unrelated staged files found: " + ($UnrelatedStaged -join ", "))
}

$PendingAll = @(Invoke-GitLines -GitArgs @("ls-files", "--others", "--modified", "--exclude-standard", "--", "usage"))
$PendingUsage = @($PendingAll | Where-Object { $_ -match '^usage/[^/]+\.jsonl$' })
$StagedUsage = @($StagedAll | Where-Object { $_ -match '^usage/[^/]+\.jsonl$' })

$RawDevice = if ($Device.Trim()) {
    $Device.Trim()
} elseif ($env:SKILLS_DEVICE_NAME) {
    $env:SKILLS_DEVICE_NAME.Trim()
} else {
    $env:COMPUTERNAME
}
$DeviceLabel = ([regex]::Replace($RawDevice, "[^A-Za-z0-9._-]+", "-")).Trim("-")
if (-not $DeviceLabel) {
    $DeviceLabel = "unknown"
}

if ($DryRun) {
    $ToCommit = @($StagedUsage + $PendingUsage | Sort-Object -Unique)
    Write-Info "Branch: $TargetBranch ($Remote)"
    if ($ToCommit.Count -gt 0) {
        Write-Info ("Would commit: " + ($ToCommit -join ", "))
    } else {
        Write-Info "No local usage/*.jsonl changes to commit."
    }
    Write-Info "Would fetch $Remote/$TargetBranch and rebase --autostash."
    if (-not $NoPush) {
        Write-Info "Would push to $Remote/$TargetBranch if local commits are ahead."
    }
    exit 0
}

if ($PendingUsage.Count -gt 0) {
    $AddArgs = @("add", "--") + $PendingUsage
    [void](Invoke-GitRun -GitArgs $AddArgs)
}

$DiffCode = Invoke-GitRun -GitArgs @("diff", "--cached", "--quiet") -AllowNonZero
if ($DiffCode -eq 1) {
    $CommitMessage = "chore(usage): sync skill usage logs ($DeviceLabel)"
    [void](Invoke-GitRun -GitArgs @("commit", "-m", $CommitMessage))
    Write-Info "Committed usage logs: $CommitMessage"
} elseif ($DiffCode -ne 0) {
    throw "Unable to inspect staged changes (exit $DiffCode)."
} else {
    Write-Info "No local usage/*.jsonl changes to commit."
}

[void](Invoke-GitRun -GitArgs @("fetch", $Remote, $TargetBranch))
$RebaseCode = Invoke-GitRun -GitArgs @("rebase", "--autostash", "$Remote/$TargetBranch") -AllowNonZero
if ($RebaseCode -ne 0) {
    [void](Invoke-GitRun -GitArgs @("rebase", "--abort") -AllowNonZero)
    throw "git rebase failed (exit $RebaseCode). Rebase aborted; resolve manually."
}

if (-not $NoPush) {
    $AheadText = Invoke-GitScalar -GitArgs @("rev-list", "--count", "$Remote/$TargetBranch..HEAD")
    $AheadCount = if ($AheadText) { [int]$AheadText } else { 0 }
    if ($AheadCount -gt 0) {
        [void](Invoke-GitRun -GitArgs @("push", $Remote, $TargetBranch))
        Write-Info "Pushed $AheadCount commit(s) to $Remote/$TargetBranch."
    } else {
        Write-Info "Already up to date with $Remote/$TargetBranch."
    }
}
