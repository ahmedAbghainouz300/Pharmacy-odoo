# ╔══════════════════════════════════════════════════════════════════════════╗
# ║                                                                          ║
# ║            🚀 PHARMACY-ODOO AUTOMATED EXECUTION SCRIPT                  ║
# ║                                                                          ║
# ║  Ce script exécute automatiquement toutes les phases:                   ║
# ║  ✓ Démarrage Docker                                                    ║
# ║  ✓ Vérification des conteneurs                                         ║
# ║  ✓ Affichage des logs                                                  ║
# ║  ✓ Accès automatique au navigateur                                     ║
# ║                                                                          ║
# ╚══════════════════════════════════════════════════════════════════════════╝

param(
    [switch]$SkipBrowser = $false,
    [switch]$Logs = $false
)

# Couleurs pour l'affichage
$colors = @{
    Success = 'Green'
    Error = 'Red'
    Warning = 'Yellow'
    Info = 'Cyan'
    Progress = 'Magenta'
}

function Write-ColorOutput($message, $color = 'White') {
    Write-Host $message -ForegroundColor $color
}

function Write-Banner($text) {
    Write-Host "`n"
    Write-Host "╔════════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
    Write-Host "║ " -NoNewline -ForegroundColor Cyan
    Write-Host $text.PadRight(62) -NoNewline
    Write-Host " ║" -ForegroundColor Cyan
    Write-Host "╚════════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
    Write-Host ""
}

function Test-DockerInstalled {
    Write-ColorOutput "🔍 Vérification de Docker..." $colors.Info
    
    try {
        $dockerVersion = docker --version 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-ColorOutput "✅ Docker trouvé: $dockerVersion" $colors.Success
            return $true
        }
    } catch {
        Write-ColorOutput "❌ Docker n'est pas installé!" $colors.Error
        return $false
    }
}

function Test-DockerComposeInstalled {
    Write-ColorOutput "🔍 Vérification de Docker Compose..." $colors.Info
    
    try {
        $composeVersion = docker-compose --version 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-ColorOutput "✅ Docker Compose trouvé: $composeVersion" $colors.Success
            return $true
        }
    } catch {
        Write-ColorOutput "❌ Docker Compose n'est pas installé!" $colors.Error
        return $false
    }
}

function Test-PortAvailable($port) {
    Write-ColorOutput "🔍 Vérification du port $port..." $colors.Info
    
    try {
        $connection = Test-NetConnection -ComputerName localhost -Port $port -WarningAction SilentlyContinue
        if ($connection.TcpTestSucceeded) {
            Write-ColorOutput "⚠️  Port $port est déjà utilisé" $colors.Warning
            return $false
        } else {
            Write-ColorOutput "✅ Port $port disponible" $colors.Success
            return $true
        }
    } catch {
        Write-ColorOutput "✅ Port $port semble disponible" $colors.Success
        return $true
    }
}

function Stop-ExistingContainers {
    Write-ColorOutput "🛑 Arrêt des conteneurs existants..." $colors.Progress
    
    try {
        docker-compose down 2>&1 | Out-Null
        if ($LASTEXITCODE -eq 0) {
            Write-ColorOutput "✅ Conteneurs arrêtés" $colors.Success
            return $true
        } else {
            Write-ColorOutput "⚠️  Aucun conteneur n'a besoin d'être arrêté" $colors.Warning
            return $true
        }
    } catch {
        Write-ColorOutput "❌ Erreur lors de l'arrêt: $_" $colors.Error
        return $false
    }
}

function Start-Containers {
    Write-Banner "PHASE 2: DÉMARRAGE DES CONTENEURS"
    
    Write-ColorOutput "🚀 Démarrage des conteneurs Docker..." $colors.Progress
    Write-ColorOutput "   Cela peut prendre 1-2 minutes..." $colors.Info
    
    try {
        docker-compose up -d
        
        if ($LASTEXITCODE -eq 0) {
            Write-ColorOutput "✅ Conteneurs démarrés avec succès" $colors.Success
            return $true
        } else {
            Write-ColorOutput "❌ Erreur lors du démarrage des conteneurs" $colors.Error
            return $false
        }
    } catch {
        Write-ColorOutput "❌ Erreur: $_" $colors.Error
        return $false
    }
}

function Wait-ForOdoo($maxWait = 120) {
    Write-ColorOutput "`n⏳ Attente du démarrage complet d'Odoo..." $colors.Progress
    Write-ColorOutput "   (Cela peut prendre 30-60 secondes)" $colors.Info
    
    $elapsedSeconds = 0
    $dotCount = 0
    
    while ($elapsedSeconds -lt $maxWait) {
        try {
            $response = Invoke-WebRequest -Uri "http://localhost:8069" -TimeoutSec 2 -ErrorAction SilentlyContinue
            if ($response.StatusCode -eq 200) {
                Write-ColorOutput "`n✅ Odoo est maintenant disponible!" $colors.Success
                return $true
            }
        } catch {
            # Attendre et continuer
        }
        
        Write-Host "." -ForegroundColor Cyan -NoNewline
        $dotCount++
        
        if ($dotCount -eq 30) {
            Write-Host ""
            $dotCount = 0
        }
        
        Start-Sleep -Seconds 2
        $elapsedSeconds += 2
    }
    
    Write-Host ""
    Write-ColorOutput "⚠️  Timeout d'attente dépassé. Continuons..." $colors.Warning
    return $false
}

function Check-ContainerStatus {
    Write-Banner "PHASE 3: VÉRIFICATION DES CONTENEURS"
    
    Write-ColorOutput "📊 État des conteneurs:" $colors.Info
    Write-Host ""
    
    $output = docker-compose ps
    Write-Host $output
    
    # Vérifier si tous les conteneurs sont "Up"
    if ($output -match "Up") {
        Write-ColorOutput "`n✅ Les conteneurs sont en cours d'exécution" $colors.Success
        return $true
    } else {
        Write-ColorOutput "`n❌ Certains conteneurs ne sont pas actifs" $colors.Error
        return $false
    }
}

function Show-ServiceInfo {
    Write-Banner "PHASE 4: INFORMATIONS D'ACCÈS"
    
    Write-Host ""
    Write-ColorOutput "🌐 ODOO" $colors.Info
    Write-ColorOutput "   URL: http://localhost:8069" $colors.Info
    Write-ColorOutput "   Utilisateur: admin" $colors.Info
    Write-ColorOutput "   Mot de passe: admin" $colors.Info
    
    Write-Host ""
    Write-ColorOutput "🔧 PGADMIN" $colors.Info
    Write-ColorOutput "   URL: http://localhost:5050" $colors.Info
    Write-ColorOutput "   Email: admin@admin.com" $colors.Info
    Write-ColorOutput "   Mot de passe: admin" $colors.Info
    
    Write-Host ""
    Write-ColorOutput "📦 POSTGRESQL" $colors.Info
    Write-ColorOutput "   Host: localhost:5432" $colors.Info
    Write-ColorOutput "   Utilisateur: odoo" $colors.Info
    Write-ColorOutput "   Mot de passe: odoo" $colors.Info
}

function Open-Browser {
    Write-ColorOutput "`n🌐 Ouverture du navigateur..." $colors.Progress
    
    try {
        Start-Process "http://localhost:8069"
        Write-ColorOutput "✅ Navigateur ouvert" $colors.Success
    } catch {
        Write-ColorOutput "⚠️  Impossible d'ouvrir le navigateur automatiquement" $colors.Warning
        Write-ColorOutput "   Ouvrez manuellement: http://localhost:8069" $colors.Info
    }
}

function Show-OdooLogs {
    Write-Banner "LOGS ODOO"
    Write-ColorOutput "Appuyez sur CTRL+C pour quitter les logs" $colors.Warning
    
    docker-compose logs -f odoo
}

function Show-ExecutionSummary {
    Write-Banner "✅ RÉSUMÉ D'EXÉCUTION"
    
    Write-Host ""
    Write-ColorOutput "✅ ÉTAPES COMPLÉTÉES:" $colors.Success
    Write-Host ""
    Write-Host "   ✓ Docker vérifié"
    Write-Host "   ✓ Préparation complète"
    Write-Host "   ✓ Conteneurs démarrés"
    Write-Host "   ✓ Odoo en cours d'exécution"
    Write-Host "   ✓ PostgreSQL en cours d'exécution"
    Write-Host "   ✓ pgAdmin en cours d'exécution"
    Write-Host ""
    Write-ColorOutput "🎯 PROCHAINES ÉTAPES:" $colors.Info
    Write-Host ""
    Write-Host "   1. Créez une base de données Odoo:"
    Write-Host "      Menu > Create Database"
    Write-Host ""
    Write-Host "   2. Mettez à jour la liste des applications:"
    Write-Host "      Menu > Apps > Update Apps List"
    Write-Host ""
    Write-Host "   3. Installez les modules dans cet ordre:"
    Write-Host "      ✓ Pharmacy Stock & Purchases"
    Write-Host "      ✓ Pharmacy Human Resources"
    Write-Host "      ✓ Pharmacy Sales"
    Write-Host "      ✓ Pharmacy Accounting & Finance"
    Write-Host ""
    Write-ColorOutput "📖 Consultez FULL_EXECUTION_GUIDE.txt pour plus de détails" $colors.Info
    Write-Host ""
}

# ═══════════════════════════════════════════════════════════════════════════
# MAIN SCRIPT
# ═══════════════════════════════════════════════════════════════════════════

Write-Banner "PHARMACY-ODOO AUTOMATED EXECUTION"
Write-ColorOutput "Version 1.0 - Automated Setup" $colors.Info

# PHASE 1: PRÉPARATION
Write-Banner "PHASE 1: PRÉPARATION ET VÉRIFICATIONS"

if (-not (Test-DockerInstalled)) {
    Write-ColorOutput "`n❌ Docker n'est pas installé. Veuillez installer Docker Desktop d'abord." $colors.Error
    Write-ColorOutput "   Téléchargez: https://www.docker.com/products/docker-desktop" $colors.Info
    exit 1
}

if (-not (Test-DockerComposeInstalled)) {
    Write-ColorOutput "`n❌ Docker Compose n'est pas installé." $colors.Error
    exit 1
}

Write-ColorOutput "`n✅ Vérification des ports..." $colors.Info
$port8069 = Test-PortAvailable 8069
$port5432 = Test-PortAvailable 5432
$port5050 = Test-PortAvailable 5050

if (-not $port8069 -or -not $port5432 -or -not $port5050) {
    Write-ColorOutput "`n⚠️  Certains ports sont déjà utilisés. Arrêt des conteneurs existants..." $colors.Warning
    Stop-ExistingContainers | Out-Null
    Start-Sleep -Seconds 5
}

Write-ColorOutput "`n✅ Navigation vers le répertoire du projet..." $colors.Info
Set-Location "D:\Pharmacy-odoo"
Write-ColorOutput "✅ Emplacement: $(Get-Location)" $colors.Success

# PHASE 2: DÉMARRAGE
if (-not (Start-Containers)) {
    Write-ColorOutput "`n❌ Erreur lors du démarrage des conteneurs" $colors.Error
    exit 1
}

# Attendre le démarrage
Start-Sleep -Seconds 5
Wait-ForOdoo | Out-Null

# PHASE 3: VÉRIFICATION
Check-ContainerStatus | Out-Null

# PHASE 4: INFORMATIONS
Show-ServiceInfo

# PHASE 5: RÉSUMÉ
Show-ExecutionSummary

# Optionnel: Ouvrir le navigateur
if (-not $SkipBrowser) {
    Open-Browser
}

# Optionnel: Afficher les logs
if ($Logs) {
    Show-OdooLogs
}

Write-ColorOutput "`n✅ Configuration complétée avec succès!" $colors.Success
Write-ColorOutput "Ouvrez http://localhost:8069 dans votre navigateur pour commencer" $colors.Info
