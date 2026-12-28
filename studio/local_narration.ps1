param(
    [Parameter(Mandatory=$true)][string]$ProjectFile,
    [Parameter(Mandatory=$true)][string]$OutputDirectory
)
$ErrorActionPreference = 'Stop'
$project = Get-Content -LiteralPath $ProjectFile -Raw -Encoding UTF8 | ConvertFrom-Json
if ($project.schema_version -ne 1 -or $project.scenes.Count -lt 1 -or $project.scenes.Count -gt 12) { throw 'Invalid local project' }
if (Test-Path -LiteralPath $OutputDirectory) { throw 'Use a new output directory; do not overwrite existing audio' }
$voice = New-Object -ComObject SAPI.SpVoice
$selected = $null
for($index=0; $index -lt $voice.GetVoices().Count; $index++) {
    $candidate = $voice.GetVoices().Item($index)
    if($candidate.GetAttribute('Language') -eq '416') { $selected = $candidate; break }
}
if($null -eq $selected) { throw 'No local Brazilian Portuguese voice available. No external fallback is used.' }
$voice.Voice = $selected
$voice.Rate = 3
New-Item -ItemType Directory -Path $OutputDirectory | Out-Null
$sceneIndex = 0
foreach($scene in $project.scenes) {
    if($scene.narration -isnot [string] -or $scene.narration.Length -gt 500) { throw 'Invalid narration' }
    $sceneIndex++
    $filePath = Join-Path (Resolve-Path -LiteralPath $OutputDirectory) ('scene-{0:d2}.wav' -f $sceneIndex)
    $stream = New-Object -ComObject SAPI.SpFileStream
    try {
        $stream.Format.Type = 22
        $stream.Open($filePath, 3, $false)
        $voice.AudioOutputStream = $stream
        # Plain text only. Writes to WAV, never to speakers or a remote provider.
        $voice.Speak($scene.narration, 16) | Out-Null
    } finally { $stream.Close() }
}
[pscustomobject]@{provider='Windows SAPI local';voice=$selected.GetDescription();rate=$voice.Rate;scene_count=$sceneIndex;external_calls=0} |
    ConvertTo-Json | Set-Content -LiteralPath (Join-Path $OutputDirectory 'voice-manifest.json') -Encoding UTF8
