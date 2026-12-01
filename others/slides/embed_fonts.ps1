# Saves the restyled Signal deck with its fonts embedded (Source Serif 4, DM Sans, IBM Plex Mono: all under the
# Open Font License, embedding allowed), so it shows correctly on a PC without them, such as the classroom PC.
#   powershell -NoProfile -ExecutionPolicy Bypass -File others\slides\embed_fonts.ps1
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$raw  = Join-Path $here "animated\signal_deckstyle_unembedded.pptx"
$out  = Join-Path $here "CSE499B_Final_Presentation_Signal_deckstyle.pptx"
$ppt = New-Object -ComObject PowerPoint.Application
try {
    $p = $ppt.Presentations.Open($raw, $true, $false, $false)    # read-only, untitled copy, no window
    $p.SaveAs($out, 24, -1)                                        # 24 = .pptx; -1 = embed TrueType fonts
    $p.Close()
} finally {
    if ($ppt.Presentations.Count -eq 0) { $ppt.Quit() }           # close PowerPoint only if nothing else is open
}
Add-Type -AssemblyName System.IO.Compression.FileSystem
$zip = [IO.Compression.ZipFile]::OpenRead($out)
$fonts = $zip.Entries | Where-Object { $_.FullName -like "ppt/fonts/*" } | ForEach-Object { $_.FullName }
$zip.Dispose()
"saved $out with $($fonts.Count) embedded font files"
