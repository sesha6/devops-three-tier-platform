param(
    [Parameter(Mandatory = $true)]
    [string]$RepositoryUri,

    [string]$Region = "ap-south-1",
    [string]$Tag = "manual"
)

$ErrorActionPreference = "Stop"

foreach ($command in @("aws", "docker")) {
    if (-not (Get-Command $command -ErrorAction SilentlyContinue)) {
        throw "Required command '$command' is missing. Install it and reopen PowerShell."
    }
}

# Confirms the AWS CLI is authenticated before attempting an ECR operation.
aws sts get-caller-identity | Out-Null
$registryHost = ($RepositoryUri -split "/")[0]
aws ecr get-login-password --region $Region | docker login --username AWS --password-stdin $registryHost

docker build -t "task-tracker-api:$Tag" ./app
docker tag "task-tracker-api:$Tag" "$RepositoryUri`:$Tag"
docker push "$RepositoryUri`:$Tag"
docker logout $registryHost
Write-Host "Pushed $RepositoryUri`:$Tag"
