# win.ps1: chạy bộ công cụ thẳng trên Windows. Không cần Ubuntu, không cần quyền quản trị.
#   powershell -NoProfile -ExecutionPolicy Bypass -File win.ps1 bat_dau            tải hoặc cập nhật kho, cài những gì thiếu
#   powershell -NoProfile -ExecutionPolicy Bypass -File win.ps1 lam.sh DL10B07 "D:\Bài giảng\vao" "D:\Bài giảng\ra"
# Lệnh nào của kho cũng gọi được theo kiểu dòng cuối, đường dẫn viết kiểu Windows. NHAP=1, DE_LEN=1 đặt trước tên lệnh.
# Mọi thứ cài thêm nằm trong %USERPROFILE%\.cache\pptx-to-story, muốn gỡ thì xoá thư mục đó.
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
try { [Console]::OutputEncoding = New-Object Text.UTF8Encoding $false } catch {}
$KHO = Join-Path $HOME 'pptx-to-story'
if (Test-Path (Join-Path $PSScriptRoot 'lam.sh')) { $KHO = $PSScriptRoot }
$LAI = 'powershell -NoProfile -ExecutionPolicy Bypass -File "' + (Join-Path $KHO 'win.ps1') + '"'
$MAY = Join-Path $HOME '.cache\pptx-to-story'
$PY = Join-Path $MAY 'python\tools\python.exe'

function Dung($x) { Write-Output ('DỪNG: ' + $x); exit 1 }
function Tai {
  if (Test-Path (Join-Path $KHO '.git')) {
    if (Get-Command git -ErrorAction SilentlyContinue) {
      $ErrorActionPreference = 'Continue'; git -C $KHO pull --ff-only -q; if ($LASTEXITCODE) { Write-Output 'Chưa cập nhật được kho, dùng bản đang có.' }; $ErrorActionPreference = 'Stop'
    }
    return
  }
  $t = Join-Path ([IO.Path]::GetTempPath()) ('pptx-to-story-' + [Guid]::NewGuid().ToString('N')); New-Item -ItemType Directory $t | Out-Null
  try {
    [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest -UseBasicParsing 'https://codeload.github.com/ncthangtt/pptx-to-story/zip/refs/heads/main' -OutFile (Join-Path $t 'a.zip')
    Expand-Archive (Join-Path $t 'a.zip') $t
    New-Item -ItemType Directory -Force $KHO | Out-Null
    Copy-Item (Join-Path (Join-Path $t 'pptx-to-story-main') '*') $KHO -Recurse -Force
  } catch {
    if (-not (Test-Path (Join-Path $KHO 'lam.sh'))) { Dung ('không tải được kho từ GitHub (' + $_.Exception.Message + '). Nhờ người dùng tải pptx-to-story.zip rồi giải nén vào ' + $KHO) }
    Write-Output 'Chưa cập nhật được kho, dùng bản đang có.'
  } finally { Remove-Item $t -Recurse -Force -ErrorAction SilentlyContinue }
}
function CaiPython {   # Python riêng của công cụ, gói chính thức trên nuget.org, không đụng tới Python của máy
  if (Test-Path $PY) { return }
  $t = Join-Path $MAY 'python_tai'; $f = $t + '.zip'
  try {
    New-Item -ItemType Directory -Force $MAY | Out-Null
    Remove-Item $t, $f -Recurse -Force -ErrorAction SilentlyContinue
    [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest -UseBasicParsing 'https://api.nuget.org/v3-flatcontainer/python/3.12.10/python.3.12.10.nupkg' -OutFile $f
    if ((Get-FileHash $f -Algorithm SHA256).Hash -ne '0eb85c2dfccccf1b17352de4c397f69194035b7d37149eacc16f1147d93de3b8') { throw 'file tải về bị hỏng' }
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [IO.Compression.ZipFile]::ExtractToDirectory($f, $t)
    Remove-Item (Join-Path $MAY 'python') -Recurse -Force -ErrorAction SilentlyContinue
    Move-Item $t (Join-Path $MAY 'python')
  } catch { Dung ('không cài được Python (' + $_.Exception.Message + '). Kiểm tra mạng rồi chạy lại') } finally { Remove-Item $f -Force -ErrorAction SilentlyContinue }
}
function Chay([string[]]$a) {
  while ($a.Count -and $a[0] -cmatch '^(NHAP|DE_LEN|MON)=([A-Za-z0-9]*)$') { Set-Item ('env:' + $Matches[1]) $Matches[2]; $a = @($a | Select-Object -Skip 1) }
  $script:MA = 2
  if (-not $a.Count) { Write-Output 'Thiếu tên lệnh, ví dụ lam.sh, ra_soat.py'; return }
  $n = (Split-Path $a[0] -Leaf) -replace '\.sh$', '.py'
  if ($n -eq 'cai_dat.py') { $n = 'cai_dat_win.py' }
  $s = Join-Path $KHO $n
  if ($a[0] -match '[\\/]' -and (Test-Path (Join-Path $KHO $a[0]))) { $s = Join-Path $KHO $a[0] }
  if ($s -notlike '*.py' -or -not (Test-Path $s)) { Write-Output ('Kho không có lệnh ' + $a[0]); return }
  if (-not (Test-Path $PY)) { Dung ('máy chưa cài xong. Chạy: ' + $LAI + ' bat_dau') }
  $env:PYTHONUTF8 = '1'; $env:PYTHONUNBUFFERED = '1'; $env:PYTHONDONTWRITEBYTECODE = '1'; $env:PYTHONNOUSERSITE = '1'
  $env:PYTHONHOME = $null; $env:PYTHONPATH = $null
  # bỏ dấu \ cuối đường dẫn: nếu có dấu cách thì PowerShell ghép \" làm hỏng tham số
  $b = @($a | Select-Object -Skip 1 | ForEach-Object { if ($_ -match '^.:\\+$') { $_.Substring(0, 2) + '/' } else { $_.TrimEnd('\') } })
  $ErrorActionPreference = 'Continue'
  & $PY $s @b
  $script:MA = $LASTEXITCODE
}

if (-not $args.Count) { Get-Content $PSCommandPath -Encoding UTF8 -TotalCount 5; exit 2 }
switch ([string]$args[0]) {
  'tai' { Tai; Write-Output ('Kho ở ' + $KHO); exit 0 }
  'bat_dau' {
    if (-not [Environment]::Is64BitOperatingSystem) { Dung 'cần Windows 64 bit' }
    Tai; Write-Output ('Kho ở ' + $KHO)
    Write-Output 'Lần đầu tải khoảng 250 MB, chờ vài phút.'
    CaiPython; Chay @('cai_dat.sh'); if ($MA) { Dung 'cài chưa xong, xem lỗi ở trên' }
    Write-Output ('SẴN SÀNG. Đọc ' + (Join-Path $KHO 'AGENTS.md') + ' rồi làm tiếp. Mọi lệnh của kho gọi bằng: ' + $LAI + ' <lệnh> <tham số>'); exit 0
  }
  default { Chay ([string[]]$args); exit $MA }
}
