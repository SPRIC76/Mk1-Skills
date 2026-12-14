# Groundwork 1.0.0.0 | PowerShell 7 | adds the research-first reminder to your agent's hook settings
#
# What it does, for one platform per run (-Platform claude, cursor or codex; claude when not given):
#   claude  %USERPROFILE%\.claude\settings.json   UserPromptSubmit: the note on each prompt that asks for a build
#   cursor  %USERPROFILE%\.cursor\hooks.json      sessionStart: the note once per conversation (its per-prompt
#                                                 hook can only allow or block, so it cannot carry a note)
#   codex   %CODEX_HOME%\hooks.json (or %USERPROFILE%\.codex\hooks.json)   UserPromptSubmit, as for claude.
#           Codex then waits for the user to trust the new hook in its own /hooks screen.
# It copies the file beside itself first, adds one hook that runs research_first.py from this same folder,
# reads the file back, runs the hook once on a sample, and restores the copy if either check fails. Run twice,
# it changes nothing the second time. Nothing else in the file is touched. An agent never runs this against
# the real file where the host refuses it: then it is the user's Run.
# Undo: copy the backup it names back over the file, or delete the entry it added.
# It ends in one RESULT line, and keeps its own log under %TEMP%.
param(
    [ValidateSet("claude", "cursor", "codex")] [string] $Platform = "claude",
    [string] $Settings = ""
)
$ErrorActionPreference = "Stop"
$stamp = Get-Date -Format "yyyyMMdd-HHmmss-fff"
$logPath = Join-Path $env:TEMP "groundwork-research-first-install-$Platform-$stamp.log"
Start-Transcript -Path $logPath -Force | Out-Null
trap {
    Write-Output "RESULT: ERROR: $_ - log $logPath"
    try { Stop-Transcript | Out-Null } catch {}
    exit 1
}
function Finish([string] $result, [int] $code) {
    Write-Output "RESULT: $result"
    Stop-Transcript | Out-Null
    exit $code
}
if (-not $Settings) {
    $Settings = switch ($Platform) {
        "claude" { Join-Path $env:USERPROFILE ".claude\settings.json" }
        "cursor" { Join-Path $env:USERPROFILE ".cursor\hooks.json" }
        "codex"  { Join-Path ($(if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $env:USERPROFILE ".codex" })) "hooks.json" }
    }
}
$event = if ($Platform -eq "cursor") { "sessionStart" } else { "UserPromptSubmit" }
# Cursor lists handlers flat ({command}); Claude Code and Codex nest them ({hooks: [{type, command}]}).
function Has-Hook($data, [string] $command) {
    if (-not $data.Contains("hooks") -or -not $data["hooks"].Contains($event)) { return $false }
    foreach ($m in @($data["hooks"][$event])) {
        if ($m["command"] -eq $command) { return $true }
        foreach ($h in @($m["hooks"])) { if ($h -and $h["command"] -eq $command) { return $true } }
    }
    return $false
}
$hook = Join-Path $PSScriptRoot "research_first.py"
if (-not (Test-Path $hook)) { Finish "ERROR: $hook is not there - nothing changed; log $logPath" 1 }
$command = 'python -B "' + ($hook -replace '\\', '/') + '"'
if ($Platform -eq "cursor") {
    $command += " --session"
    $said = '{}' | python -B $hook --session
} else {
    $said = '{"prompt":"make the sword swing animations"}' | python -B $hook
}
if ($LASTEXITCODE -ne 0 -or "$said" -notmatch "Research first") {
    Finish "ERROR: the reminder did not answer a sample - nothing changed; log $logPath" 1
}
$data = if (Test-Path $Settings) { Get-Content $Settings -Raw -Encoding UTF8 | ConvertFrom-Json -AsHashtable } else { [ordered]@{} }
if ($null -eq $data) { $data = [ordered]@{} }
if (Has-Hook $data $command) { Finish "already installed for $Platform - nothing changed; log $logPath" 0 }
$backup = "$Settings.bak-$stamp"
if (Test-Path $Settings) { Copy-Item $Settings $backup; Write-Output "Copied the file first: $backup" }
else { New-Item -ItemType Directory -Force -Path (Split-Path $Settings) | Out-Null }
if ($Platform -eq "cursor" -and -not $data.Contains("version")) { $data["version"] = 1 }
if (-not $data.Contains("hooks")) { $data["hooks"] = [ordered]@{} }
if (-not $data["hooks"].Contains($event)) { $data["hooks"][$event] = @() }
$entry = if ($Platform -eq "cursor") { [ordered]@{ command = $command; timeout = 10 } }
         else { [ordered]@{ hooks = @([ordered]@{ type = "command"; command = $command; timeout = 10 }) } }
$data["hooks"][$event] = @($data["hooks"][$event]) + @($entry)
$json = ConvertTo-Json -InputObject $data -Depth 32
[IO.File]::WriteAllText($Settings, $json + "`n", (New-Object Text.UTF8Encoding $false))
$check = Get-Content $Settings -Raw -Encoding UTF8 | ConvertFrom-Json -AsHashtable
if (-not (Has-Hook $check $command)) {
    if (Test-Path $backup) { Copy-Item $backup $Settings -Force } else { Remove-Item $Settings -Force }
    Finish "ERROR: the hook did not read back, so the file was put back; log $logPath" 1
}
$kept = if (Test-Path $backup) { "file copied first to $backup" } else { "the file is new: $Settings" }
$tail = if ($Platform -eq "codex") { " Codex runs it only after you trust it in its /hooks screen." } else { "" }
Finish "the research-first reminder is installed for $Platform; new sessions use it; $kept; log $logPath.$tail" 0
