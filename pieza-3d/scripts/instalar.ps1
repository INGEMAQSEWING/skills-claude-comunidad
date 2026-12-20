# Instala lo que necesita la skill pieza-3d, sin tocar el Python del sistema ni el de EDWIN CNC 3D.
# Crea C:\dev\pieza3d-env con un Python 3.12 propio (descargado por uv).
# Uso:  powershell -ExecutionPolicy Bypass -File instalar.ps1

$ErrorActionPreference = "Stop"
$env_dir = "C:\dev\pieza3d-env"

Write-Host "1/3 Instalando uv (administrador de Python)..."
$uv = (Get-Command uv -ErrorAction SilentlyContinue).Source
if (-not $uv) {
    py -m pip install --user --quiet uv
    $uv = Join-Path (py -c "import sysconfig;print(sysconfig.get_path('scripts','nt_user'))") "uv.exe"
}

Write-Host "2/3 Creando el entorno $env_dir con Python 3.12..."
if (-not (Test-Path "$env_dir\Scripts\python.exe")) { & $uv venv --python 3.12 $env_dir }

Write-Host "3/3 Instalando build123d, bd_warehouse, trimesh, manifold3d, OpenCV..."
& $uv pip install --python "$env_dir\Scripts\python.exe" build123d bd_warehouse trimesh manifold3d opencv-python-headless imageio-ffmpeg matplotlib scipy rtree

Write-Host ""
& "$env_dir\Scripts\python.exe" (Join-Path $PSScriptRoot "doctor.py")
