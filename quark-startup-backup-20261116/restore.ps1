# 还原夸克网盘开机自启动（2026-11-16 备份）
# 用法：右键“使用 PowerShell 运行”，或在 pwsh 中执行 .\restore.ps1
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path

# 1) 恢复 HKCU Run 中的两条夸克自启动项
$run = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run'
Set-ItemProperty -Path $run -Name 'quark_cloud_drive' -Value '"D:\夸克网盘\QuarkCloudDrive\quark_cloud_drive.exe" --launch-from=loginitem --brand-clouddrive'
$upd = '"C:\Users\Administrator\AppData\Local\QuarkCloudDriveUpdater\QuarkCloudDriveUpdater\1.0.0.11\updater.exe" --wake --enable-logging --vmodule=*/components/winhttp/*=1,*/components/update_client/*=2,*/chrome/updater/*=2,*/chrome/updater/quark/*=2,*/quark/utils/*=2,*/quark/common/cms/*=2,*/quattro/common/ut/*=1'
Set-ItemProperty -Path $run -Name 'QuarkCloudDriveUpdaterTaskUser1.0.0.11' -Value $upd
Write-Host '[1/3] HKCU Run 两条已恢复'

# 2) 恢复计划任务的“登录触发”
$tp = '\QuarkCloudDriveUpdaterUser\QuarkCloudDriveUpdater\'
$tn = 'QuarkCloudDriveUpdaterTaskUser1.0.0.11{8AC8BDD1-C33A-48F2-BDD7-8CA040105286}'
$t = Get-ScheduledTask -TaskPath $tp -TaskName $tn
$triggers = @($t.Triggers)
foreach ($tr in $triggers) {
  if ($tr.CimClass.CimClassName -eq 'MSFT_TaskLogonTrigger') { $tr.Enabled = $true }
}
Set-ScheduledTask -TaskPath $tp -TaskName $tn -Trigger $triggers | Out-Null
Write-Host '[2/3] 计划任务登录触发已恢复'

# 3) 恢复夸克 App 内“开机自启动”开关
$pref = "$env:LOCALAPPDATA\QuarkCloudDrive\User Data\preference.json"
$bakPref = Join-Path $here 'preference.json.bak'
if ((Test-Path -LiteralPath $bakPref) -and -not (Get-Process -Name 'quark_cloud_drive' -ErrorAction SilentlyContinue)) {
  Copy-Item -LiteralPath $bakPref -Destination $pref -Force
  Write-Host '[3/3] App 内开关已恢复（请先确认夸克已完全退出）'
} else {
  Write-Host '[3/3] 跳过：夸克仍在运行，请退出后手动把 preference.json.bak 覆盖回去'
}
Write-Host '全部还原完成。'
