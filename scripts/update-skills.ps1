$RootDir = Split-Path -Parent $PSScriptRoot
npx skills update
python "$PSScriptRoot\sync_overrides.py" apply
git -C $RootDir status -s
git -C $RootDir diff --stat
