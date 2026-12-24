# SPDX-License-Identifier: MIT
# Link every skill here into Claude Code's skills folder, so an update to this clone is live at once.
# Run it again after adding a skill. It never replaces something that is already there.
param([string]$Target = (Join-Path $HOME '.claude\skills'))
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force $Target | Out-Null
foreach ($skill in Get-ChildItem -Directory (Join-Path $PSScriptRoot 'skills')) {
    $link = Join-Path $Target $skill.Name
    if (Test-Path $link) {
        $item = Get-Item $link
        if ($item.LinkType -and @($item.Target) -contains $skill.FullName) { "$($skill.Name): already linked" }
        else { "$($skill.Name): SKIPPED, something else has this name" }
        continue
    }
    New-Item -ItemType Junction -Path $link -Target $skill.FullName | Out-Null
    "$($skill.Name): linked"
}
