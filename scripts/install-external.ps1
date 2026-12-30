param(
    [string[]]$Name,
    [switch]$List,
    [switch]$SkipOverrides
)

$ErrorActionPreference = "Stop"

$RootDir = Split-Path -Parent $PSScriptRoot
$ManifestPath = Join-Path $RootDir "external-skills.json"
$GitignorePath = Join-Path $RootDir ".gitignore"
$SkillsDir = Join-Path $RootDir "skills"

if (-not (Test-Path $ManifestPath)) {
    Write-Error "Manifest not found: $ManifestPath"
    exit 1
}

$Manifest = Get-Content -Path $ManifestPath -Raw -Encoding UTF8 | ConvertFrom-Json
$AllEntries = @($Manifest.skills)

if ($AllEntries.Count -eq 0) {
    Write-Host "No external skills configured in external-skills.json."
    exit 0
}

if ($List) {
    foreach ($Entry in $AllEntries) {
        $IsEnabled = if ($null -eq $Entry.enabled) { $true } else { [bool]$Entry.enabled }
        $SkillMd = Join-Path (Join-Path $SkillsDir $Entry.name) "SKILL.md"
        $Status = if (Test-Path $SkillMd) { "installed" } else { "not-installed" }
        $Flag = if ($IsEnabled) { "default" } else { "optional" }
        Write-Host ("{0,-28} {1,-14} {2,-10} {3}" -f $Entry.name, $Status, $Flag, $Entry.source)
    }
    exit 0
}

$Targets = @()
if ($Name -and $Name.Count -gt 0) {
    $ByName = @{}
    foreach ($Entry in $AllEntries) {
        $ByName[$Entry.name] = $Entry
    }
    foreach ($Requested in $Name) {
        if (-not $ByName.ContainsKey($Requested)) {
            Write-Error "Skill '$Requested' is not defined in external-skills.json."
            exit 1
        }
        $Targets += $ByName[$Requested]
    }
} else {
    foreach ($Entry in $AllEntries) {
        $IsEnabled = if ($null -eq $Entry.enabled) { $true } else { [bool]$Entry.enabled }
        if ($IsEnabled) {
            $Targets += $Entry
        }
    }
}

if ($Targets.Count -eq 0) {
    Write-Host "No matching external skills to install."
    exit 0
}

$IgnoreLines = if (Test-Path $GitignorePath) {
    @(Get-Content -Path $GitignorePath -Encoding UTF8 | ForEach-Object { $_.Trim() })
} else {
    @()
}

$Failed = @()
$InstalledCount = 0

foreach ($Entry in $Targets) {
    $IgnoreEntry = "skills/$($Entry.name)/"
    if ($IgnoreLines -notcontains $IgnoreEntry) {
        Add-Content -Path $GitignorePath -Value $IgnoreEntry -Encoding UTF8
        $IgnoreLines += $IgnoreEntry
        Write-Host "Added '$IgnoreEntry' to .gitignore"
    }

    $Provider = if ($Entry.provider) { $Entry.provider } else { "npx-skills" }

    if ($Provider -eq "npx-skills") {
        $CmdArgs = @("skills", "add", $Entry.source)
        if ($Entry.skill) {
            $CmdArgs += @("--skill", $Entry.skill)
        }
        $CmdArgs += @("--global", "--yes")
        if ($Entry.extraArgs) {
            $CmdArgs += @($Entry.extraArgs)
        }

        Write-Host "Installing '$($Entry.name)' from '$($Entry.source)'..."
        & npx @CmdArgs
        if ($LASTEXITCODE -ne 0) {
            Write-Warning "Failed to install '$($Entry.name)' (exit code $LASTEXITCODE)."
            $Failed += $Entry.name
        } else {
            $InstalledCount += 1
        }
    } else {
        Write-Warning "Unsupported provider '$Provider' for '$($Entry.name)'."
        $Failed += $Entry.name
    }
}

if ($InstalledCount -gt 0 -and -not $SkipOverrides) {
    $SyncScript = Join-Path $PSScriptRoot "sync_overrides.py"
    if (Test-Path $SyncScript) {
        & python $SyncScript apply
    }
}

if ($Failed.Count -gt 0) {
    Write-Error ("Failed skills: " + ($Failed -join ", "))
    exit 1
}
