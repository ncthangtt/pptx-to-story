# Opens a .story with System.IO.Packaging (.NET), reads every part and relationship. OK means the package is valid, not that Storyline opens it.

param($f)
$ErrorActionPreference='Stop'
if($PSVersionTable.PSVersion.Major -ge 6){Add-Type -Path "$PSHOME/System.IO.Packaging.dll" -ErrorAction SilentlyContinue}else{Add-Type -AssemblyName WindowsBase}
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
