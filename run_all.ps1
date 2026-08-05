# Chaîne de traitement complète (Windows / PowerShell)
# Usage : .\run_all.ps1
# Équivalent de `make all` pour les environnements sans make.

$ErrorActionPreference = "Stop"
$env:PYTHONIOENCODING = "utf-8"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
Set-Location $PSScriptRoot

$etapes = @(
    @{ Nom = "Contrôle qualité de la source"; Script = "src/controle_qualite.py" },
    @{ Nom = "Construction de la base SQLite"; Script = "src/build_database.py" },
    @{ Nom = "Exécution des requêtes SQL";     Script = "src/run_sql.py" },
    @{ Nom = "Analyse et figures";             Script = "src/analyse_abonnes_ci.py" },
    @{ Nom = "Tableau de bord HTML";           Script = "src/build_dashboard.py" },
    @{ Nom = "Carrousel LinkedIn";             Script = "src/carrousel_linkedin.py" }
)

$i = 1
foreach ($etape in $etapes) {
    Write-Host "`n[$i/$($etapes.Count + 1)] $($etape.Nom)" -ForegroundColor Cyan
    python $etape.Script | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Échec : $($etape.Script)" }
    Write-Host "      OK" -ForegroundColor Green
    $i++
}

Write-Host "`n[$i/$($etapes.Count + 1)] Tests de qualité et de non-régression" -ForegroundColor Cyan
python -m pytest -q
if ($LASTEXITCODE -ne 0) { throw "Des tests ont échoué." }

Write-Host "`nChaîne complète exécutée avec succès." -ForegroundColor Green
Write-Host "  · outputs/rapport_qualite.md   contrôle qualité de la source"
Write-Host "  · outputs/resultats_sql.md     résultats des 5 requêtes"
Write-Host "  · figures/*.png                8 visualisations"
Write-Host "  · dashboard/index.html         tableau de bord interactif"
Write-Host "  · carrousel_linkedin_electrification_ci.pdf"
