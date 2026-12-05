$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$items = Get-Content -LiteralPath (Join-Path $root 'sources.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$out = Join-Path $root ('logos_' + (Get-Date -Format 'yyyyMMdd_HHmmss'))
New-Item -ItemType Directory -Path $out | Out-Null
$review = Join-Path $out 'REVIEW'
New-Item -ItemType Directory -Path $review | Out-Null
$results = @()
function Save-Image($url, $folder, $name) {
    $tmp = Join-Path $folder ($name + '.part')
    try {
        Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 15 -UserAgent 'Mozilla/5.0' -OutFile $tmp -ErrorAction Stop
        $b = [IO.File]::ReadAllBytes($tmp)
        if ($b.Length -lt 12 -or $b.Length -gt 30000000) { throw 'Unexpected file size' }
        $head = [Text.Encoding]::ASCII.GetString($b,0,[Math]::Min(4096,$b.Length))
        $ext = ''
        if ($b[0] -eq 137 -and $head.Substring(1,3) -eq 'PNG') { $ext = 'png' }
        elseif ($b[0] -eq 255 -and $b[1] -eq 216 -and $b[2] -eq 255) { $ext = 'jpg' }
        elseif ($head.StartsWith('GIF87a') -or $head.StartsWith('GIF89a')) { $ext = 'gif' }
        elseif ($head.StartsWith('RIFF') -and $head.Substring(8,4) -eq 'WEBP') { $ext = 'webp' }
        elseif ($head -match '(?is)^\s*(?:<\?xml[^>]*>\s*)?(?:<!--.*?-->\s*)*(?:<!DOCTYPE svg[^>]*>\s*)?<svg\b') { $ext = 'svg' }
        if (-not $ext) { throw 'Response is not a recognized image' }
        $nameOut = "$name.$ext"
        Move-Item -LiteralPath $tmp -Destination (Join-Path $folder $nameOut) -Force
        return $nameOut
    } catch { return $null }
    finally { if (Test-Path -LiteralPath $tmp) { Remove-Item -LiteralPath $tmp -Force } }
}
foreach ($r in $items) {
    Write-Host ('[' + $r.file + '] ' + $r.name)
    $saved = $null; $url = ''; $status = 'Manual download required'
    if ($r.direct) { $saved = Save-Image $r.direct $out $r.file; if ($saved) { $url = $r.direct; $status = 'Downloaded from listed direct URL; check visually' } }
    if (-not $saved) {
        try {
            $page = Invoke-WebRequest -Uri $r.official -UseBasicParsing -TimeoutSec 12 -UserAgent 'Mozilla/5.0'
            $found = @()
            foreach ($m in [regex]::Matches($page.Content,'(?is)<img\b[^>]*>')) {
                $tag = $m.Value
                if ($tag -notmatch '(?i)logo|логотип' -or $tag -match '(?i)placeholder|cookie|payment|partner|social') { continue }
                foreach ($a in [regex]::Matches($tag,'(?is)\b(?:src|data-src|data-original)\s*=\s*["'']([^"'']+)["'']')) {
                    $s = [Net.WebUtility]::HtmlDecode($a.Groups[1].Value)
                    try { $u = [Uri]::new([Uri]$r.official,$s); if ($u.Scheme -eq 'https' -or $u.Scheme -eq 'http') { $found += $u.AbsoluteUri } } catch {}
                }
            }
            foreach ($u in ($found | Select-Object -Unique -First 4)) {
                $saved = Save-Image $u $review $r.file
                if ($saved) { $saved = 'REVIEW/' + $saved; $url = $u; $status = 'Automatically found candidate; visual verification required'; break }
            }
        } catch {}
    }
    $results += [PSCustomObject]@{ Organization=$r.name; File=$saved; Status=$status; URL=$url; Official=$r.official; Source=$r.source; Note=$r.note }
    Write-Host ('  ' + $status)
}
$results | Export-Csv -LiteralPath (Join-Path $out 'download_report.csv') -NoTypeInformation -Encoding UTF8
Copy-Item -LiteralPath (Join-Path $root 'sources.csv') -Destination $out
Copy-Item -LiteralPath (Join-Path $root 'Open_catalog.html') -Destination $out
$zip = $out + '.zip'
Compress-Archive -Path (Join-Path $out '*') -DestinationPath $zip -Force
Write-Host ('ZIP: ' + $zip)
Write-Host ('Downloaded files or candidates: ' + @($results | Where-Object { $_.File }).Count + ' / ' + $items.Count)
Write-Host 'See download_report.csv for missing and unverified files.'
