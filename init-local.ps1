$directories = @(
    "backups",
    "cookies_autoru",
    "cookies_files_buck",
    "cookies_mailru",
    "cookies_yandex",
    "cookies_yandex_processed",
    "cookies_yandex_tmp",
    "last_combined",
    "system_files",
    "system_files/browserforge_states",
    "system_files/cookies_autoru"
)

foreach ($directory in $directories) {
    if (-not (Test-Path -LiteralPath $directory)) {
        New-Item -ItemType Directory -Path $directory | Out-Null
        Write-Host "Created $directory"
    } else {
        Write-Host "Exists $directory"
    }
}

if (-not (Test-Path -LiteralPath "config.txt") -and (Test-Path -LiteralPath "config.example.txt")) {
    Copy-Item -LiteralPath "config.example.txt" -Destination "config.txt"
    Write-Host "Created config.txt from config.example.txt"
} elseif (Test-Path -LiteralPath "config.txt") {
    Write-Host "config.txt already exists"
}
