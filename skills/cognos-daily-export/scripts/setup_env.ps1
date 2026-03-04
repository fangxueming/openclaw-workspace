param(
    [string]$DefaultUser = "rptuser"
)

$user = Read-Host "Cognos 用户名(默认: $DefaultUser)"
if ([string]::IsNullOrWhiteSpace($user)) {
    $user = $DefaultUser
}

$secure = Read-Host "Cognos 密码(输入时不回显)" -AsSecureString
$ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
try {
    $pass = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr)
} finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr)
}

if ([string]::IsNullOrWhiteSpace($pass)) {
    Write-Error "密码为空，未写入环境变量。"
    exit 1
}

[Environment]::SetEnvironmentVariable("COGNOS_USER", $user, "User")
[Environment]::SetEnvironmentVariable("COGNOS_PASS", $pass, "User")

Write-Host "已写入用户级环境变量: COGNOS_USER / COGNOS_PASS"
Write-Host "请重启 OpenClaw Gateway 进程后生效。"
exit 0

