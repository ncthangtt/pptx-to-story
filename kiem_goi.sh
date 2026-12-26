#!/bin/bash
# Mở file .story bằng System.IO.Packaging của .NET, đọc mọi part và relationship.
# Kết quả OK chỉ có nghĩa gói hợp lệ, không có nghĩa Storyline mở được.
set -e
P=~/.pwsh; [ "$1" = --cai ] || F=$(realpath "$1")
if [ ! -x $P/pwsh ]; then mkdir -p $P; curl -fsSL https://github.com/PowerShell/PowerShell/releases/download/v7.4.6/powershell-7.4.6-linux-x64.tar.gz | tar xz -C $P; chmod +x $P/pwsh; fi
[ "$1" != --cai ] || exit 0
cat > $P/kiem.ps1 <<'PS'
param($f)
$ErrorActionPreference='Stop'
Add-Type -Path "$PSHOME/System.IO.Packaging.dll" -ErrorAction SilentlyContinue
try {
  $p=[System.IO.Packaging.Package]::Open($f,'Open','Read'); $n=0; $r=0; $thieu=@()
  $rels=@($p.GetRelationships())
  foreach($x in $p.GetParts()){ $n++
    $s=$x.GetStream('Open','Read'); $s.CopyTo([IO.Stream]::Null); $s.Dispose()
    if($x.ContentType -eq 'application/vnd.openxmlformats-package.relationships+xml'){continue}
    foreach($q in $x.GetRelationships()){ $r++
      if($q.TargetMode -eq 'Internal'){ $u=[System.IO.Packaging.PackUriHelper]::ResolvePartUri($x.Uri,$q.TargetUri); if(-not $p.PartExists($u)){$thieu+="$($x.Uri) -> $u"} } } }
  $p.Close(); "parts=$n relationships=$r thieu_target=$($thieu.Count)"; $thieu | Select-Object -First 20
  if($thieu.Count){exit 2}; 'OK'
} catch { "LOI: $($_.Exception.Message)"; exit 1 }
PS
DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1 $P/pwsh -NoProfile -File $P/kiem.ps1 "$F"
