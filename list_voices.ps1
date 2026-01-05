Add-Type -AssemblyName System.Speech
$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
$voices = $synth.GetInstalledVoices()

Write-Host "`n=== INSTALLED VOICES ===`n"

foreach ($voice in $voices) {
    $v = $voice.VoiceInfo
    Write-Host "Name:    $($v.Name)"
    Write-Host "Gender:  $($v.Gender)"
    Write-Host "Age:     $($v.Age)"
    Write-Host "Culture: $($v.Culture.Name)"
    Write-Host "---"
}

Write-Host "`nTo use a voice, copy its exact Name and update your config:"
Write-Host "python -c `"from assistant.config import load_config, save_config; cfg=load_config(); cfg.voice_name='VoiceNameHere'; save_config(cfg)`""
