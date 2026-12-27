# win.ps1: chạy bộ công cụ từ Windows, không cần mở WSL và không cần gõ mật khẩu Linux.
#   powershell -NoProfile -ExecutionPolicy Bypass -File win.ps1 bat_dau            tải hoặc cập nhật kho, kiểm WSL, cài những gì thiếu
#   powershell -NoProfile -ExecutionPolicy Bypass -File win.ps1 cai_wsl            cài WSL và Ubuntu (Windows hỏi quyền quản trị)
#   powershell -NoProfile -ExecutionPolicy Bypass -File win.ps1 lam.sh DL10B07 "D:\Bài giảng\vao" "D:\Bài giảng\ra"
# Lệnh nào của kho cũng gọi được theo kiểu dòng cuối, đường dẫn viết kiểu Windows. NHAP=1, DE_LEN=1 đặt trước tên lệnh.
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
$env:WSL_UTF8 = '1'
try { [Console]::OutputEncoding = New-Object Text.UTF8Encoding $false } catch {}
$OutputEncoding = [Text.Encoding]::ASCII
$KHO = Join-Path $HOME 'pptx-to-story'
if (Test-Path (Join-Path $PSScriptRoot 'lam.sh')) { $KHO = $PSScriptRoot }
$LAI = 'powershell -NoProfile -ExecutionPolicy Bypass -File "' + (Join-Path $KHO 'win.ps1') + '"'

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
function BanLinux {   # tên bản Ubuntu trong WSL, chưa có thì $null
  if (-not (Get-Command wsl.exe -ErrorAction SilentlyContinue)) { return $null }
  $ErrorActionPreference = 'Continue'
  $d = @(wsl.exe -l -q 2>$null | ForEach-Object { ($_ -replace "`0", '').Trim() } | Where-Object { $_ })
  if ($LASTEXITCODE) { return $null }
  return ($d | Where-Object { $_ -like 'Ubuntu*' } | Select-Object -First 1)
}
function Chay([string[]]$a) {   # tham số đi dưới dạng base64 nên dấu cách, dấu tiếng Việt, dấu nháy không bị hỏng
  $d = BanLinux
  if (-not $d) { Dung ('máy chưa có Ubuntu trong WSL. Chạy: ' + $LAI + ' cai_wsl') }
  $b = @($KHO) + $a | ForEach-Object { '.' + [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes([string]$_)) }
  $m = 'P=$(echo ${1#.} | base64 -d); shift; exec bash "$(wslpath -u "$P")/win.sh" "$@" </dev/null #'
  $ErrorActionPreference = 'Continue'
  $m | wsl.exe -d $d -u root --exec bash -s @b
  $script:MA = $LASTEXITCODE
}

if (-not $args.Count) { Get-Content $PSCommandPath -Encoding UTF8 -TotalCount 5; exit 2 }
switch ([string]$args[0]) {
  'tai' { Tai; Write-Output ('Kho ở ' + $KHO); exit 0 }
  'cai_wsl' {
    if (BanLinux) { Write-Output 'Đã có Ubuntu trong WSL.'; exit 0 }
    Write-Output 'Windows sẽ hỏi quyền quản trị, người dùng bấm Yes. Cửa sổ mới tải khoảng vài trăm MB.'
    try { $p = Start-Process wsl.exe -ArgumentList '--install', '-d', 'Ubuntu', '--no-launch' -Verb RunAs -Wait -PassThru } catch { Dung ('chưa được cấp quyền quản trị. Người dùng mở PowerShell bằng Run as administrator rồi chạy: wsl --install -d Ubuntu') }
    if (BanLinux) { Write-Output ('Đã có Ubuntu. Chạy tiếp: ' + $LAI + ' bat_dau'); exit 0 }
    Write-Output ('CẦN NGƯỜI DÙNG: khởi động lại máy, rồi nhắn lại để làm tiếp. Khởi động lại rồi mà lệnh bat_dau vẫn báo chưa có Ubuntu thì mở ứng dụng Ubuntu trong menu Start một lần, đặt tên và mật khẩu khi được hỏi. (mã ' + $p.ExitCode + ')'); exit 4
  }
  'bat_dau' {
    Tai; Write-Output ('Kho ở ' + $KHO)
    if (-not (BanLinux)) { Write-Output ('CHƯA CÓ WSL. Báo người dùng rồi chạy: ' + $LAI + ' cai_wsl'); exit 4 }
    Chay @('cai_dat.sh'); if ($MA) { Dung 'cài chưa xong, xem lỗi ở trên' }
    Write-Output ('SẴN SÀNG. Đọc ' + (Join-Path $KHO 'AGENTS.md') + ' rồi làm tiếp. Mọi lệnh của kho gọi bằng: ' + $LAI + ' <lệnh> <tham số>'); exit 0
  }
  default { Chay ([string[]]$args); exit $MA }
}
