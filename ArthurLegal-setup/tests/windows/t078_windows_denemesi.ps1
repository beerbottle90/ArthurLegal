<#
.SYNOPSIS
    T078 Windows denemesi: masa geçmişi kaldırıp yeniden kurunca kaybolmaz (görev dosyasındaki adımlar 1 ile 11).

.DESCRIPTION
    Pakete girmez (derle.py yalnız istemci ve bileşenleri alır). PowerShell 5.1, BOM'lu UTF-8.

    Kurulum ve kaldırma Claude Desktop'u kapatır; bu yüzden betik kendini Claude'dan ayrık bir pencerede yeniden
    başlatır (explorer üzerinden, olmazsa WMI ile) ve çağıran oturuma hemen döner. Asıl koşu o pencerede sürer:

     0  Gerçek masa geçmişi (eski yer: kurulum kökü\veri\masa-gecmisi, yeni yer: %USERPROFILE%\.arthurlegal\masa-gecmisi)
        program klasörü dışındaki bir yedeğe kopyalanır, bayt bayt doğrulanır. Yedek silinmez.
     1  Derleme: _wt-T078\ArthurLegal-setup içinde python yayin\derle.py
     2  3.6.0'dan geçiş: kurulu resmî 3.6.0'a bir deneme kaydı (eski yer), sonra aday sessiz kurulur; eski kayıtlar yeni yerde
     3  Masaya iki deneme kaydı (al_masaya_yaz); Ertuğ Claude'da bir soru sorar, Geçmiş görüntüleri (Claude, ChatGPT)
     4  Etkileşimli kaldırma, soruda Hayır (kaldırma anında eski yerde kalan kayıt da taşınır)
     5  Sessiz yeniden kurulum, Geçmiş listesi ve görüntüler
     6  Sessiz kaldırma (soru çıkmaz, geçmiş kalır), yeniden kurulum
     7  Etkileşimli kaldırma, soruda Evet (yalnız masa-gecmisi gider, .arthurlegal\uyap kalır), yeniden kurulum
     8  KALDIR.cmd: konsolda soru, Enter; kurulum klasörü gider, geçmiş kalır; yeniden kurulum
     9  MSIX denetimi: Claude Desktop'un başlattığı sunucunun kaydı ev klasöründe (adım 3'te ölçülür)
    10  F4 kapısı: yeni yere yazma izni kapalıyken (icacls) kaldırıcı ve KALDIR.cmd durur; izin geri, taşıma tamamlanır
    11  F6 kapısı: runtime\python.exe ya da bin\al.py yokken KALDIR.cmd durur; geri konunca kaldırır
    12  Son kurulum (aday), deneme kayıtları silinir, gerçek geçmiş yedekten geri konur, sayım karşılaştırılır,
        Claude Desktop yeniden açılır.

    Ertuğ'a düşen yerlerde betik Türkçe tek cümle yazar ve Enter bekler; başka hiçbir yerde beklemez.
    Rapor: %LOCALAPPDATA%\Temp\T078-deneme\rapor.md (her adımda yeniden yazılır), günlük ve kurulum günlükleri aynı
    klasörde; bitince _wt-T078\kanit\ altına da kopyalanır.

.PARAMETER YalnizDenetim
    Hiçbir şeyi değiştirmeden ön denetim: Python, ISCC, kurulu sürüm, kayıt sayıları, önceki seçim.

.PARAMETER BaslangicAdimi
    0 (varsayılan): bütün adımlar. 4: adım 0'daki yedekten sonra 4 ile 12 koşar; 1 ile 3 (ve 3'te ölçülen 9) koşmaz,
    onların ölçümleri önceki koşunun raporundan geçerlidir. Kurulu sürüm aday olmalı (A96 sapma 5: resmî 3.6.0 yeniden
    kurulmaz) ve önceki koşunun aday kurulum dosyası rapor klasöründe durmalı.

.PARAMETER Ayrik
    İç kullanım: asıl koşu (ayrık pencerede).

.EXAMPLE
    powershell -NoProfile -ExecutionPolicy Bypass -File .\t078_windows_denemesi.ps1 -YalnizDenetim
    powershell -NoProfile -ExecutionPolicy Bypass -File .\t078_windows_denemesi.ps1
    powershell -NoProfile -ExecutionPolicy Bypass -File .\t078_windows_denemesi.ps1 -BaslangicAdimi 4
#>
[CmdletBinding()]
param(
    [switch]$YalnizDenetim,
    [ValidateSet(0, 4)][int]$BaslangicAdimi = 0,
    [switch]$Ayrik
)

$ErrorActionPreference = 'Stop'

# ---------------------------------------------------------------- sabitler
$BetikYolu = $PSCommandPath
$Kurulum = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)          # ...\ArthurLegal-setup
$Wt = Split-Path -Parent $Kurulum                                         # ...\_wt-T078
$Yardimci = Join-Path $PSScriptRoot 't078_yardimci.py'
$Kok = Join-Path $env:LOCALAPPDATA 'Programs\ArthurLegal'
$Eski = Join-Path $Kok 'veri\masa-gecmisi'
$Yeni = Join-Path $env:USERPROFILE '.arthurlegal\masa-gecmisi'
$Uyap = Join-Path $env:USERPROFILE '.arthurlegal\uyap'
$RaporDir = Join-Path $env:LOCALAPPDATA 'Temp\T078-deneme'
$RaporMd = Join-Path $RaporDir 'rapor.md'
$GunlukDosyasi = Join-Path $RaporDir 'gunluk.txt'
$Kilit = Join-Path $RaporDir 'calisiyor.kilit'
$Kanit = Join-Path $Wt 'kanit'          # .gitignore'da: ekran görüntüleri yol ve masaüstü gösterir, depoya girmez
$AdayKopya = Join-Path $RaporDir 'ArthurLegal-Kurulum-T078.exe'
$KaldirmaAnahtari = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\{5B7A1E2C-9D4F-4C8B-A6E3-2F1D0C9B8A71}_is1'
$ClaudeUygulama = 'Claude_pzs8sxrjxfjjc!Claude'
$ChatGPTUygulama = 'OpenAI.Codex_2p2nqsd0c76g0!App'
$ClaudePaketi = Join-Path $env:LOCALAPPDATA 'Packages\Claude_pzs8sxrjxfjjc'
$Onek = 'T078 deneme'
$KayitDeseni = '^\d{8}-\d{6}-[0-9a-f]{6}\.json$'

$Py = 'C:\Python313\python.exe'
if (-not (Test-Path -LiteralPath $Py)) {
    $bulunan = Get-Command python -ErrorAction SilentlyContinue
    $Py = if ($bulunan) { $bulunan.Source } else { '' }
}

# ---------------------------------------------------------------- ortak yardımcılar
function Invoke-Yerel {
    <# Yerel bir programı çalıştırır; stderr ve stdout metin olarak döner. PS 5.1'de stderr 'Stop' altında hata
       sayılmasın diye bu işlevin içinde Continue. #>
    param([string]$Dosya, [string[]]$Argumanlar)
    $ErrorActionPreference = 'Continue'
    $cikti = & $Dosya @Argumanlar 2>&1 | ForEach-Object { "$_" }
    return [pscustomobject]@{ Kod = $LASTEXITCODE; Cikti = @($cikti) }
}

function Get-OncekiSecim {
    if (-not (Test-Path -LiteralPath $KaldirmaAnahtari)) { return $null }
    $o = Get-ItemProperty -LiteralPath $KaldirmaAnahtari
    return [pscustomobject]@{
        Surum   = $o.DisplayVersion
        Moduller = $o.'Inno Setup CodeFile: Moduller'
        Kimlik  = $o.'Inno Setup CodeFile: Kimlik'
        Asistan = $o.'Inno Setup CodeFile: Asistan'
        Arayuz  = $o.'Inno Setup CodeFile: Arayuz'
    }
}

function Get-Kayitlar([string]$Klasor) {
    if (-not (Test-Path -LiteralPath $Klasor)) { return @() }
    return @(Get-ChildItem -LiteralPath $Klasor -File | Where-Object { $_.Name -match $KayitDeseni } |
             ForEach-Object { $_.BaseName })
}

function Get-KuruluTur {
    <# 'yok', 'resmi-3.6.0', 'aday' (T078 kodu: ortak.masa_gecmisini_tasi var) ya da 'baska:<sürüm>' #>
    $aktif = Join-Path $Kok 'aktif.txt'
    if (-not (Test-Path -LiteralPath (Join-Path $Kok 'bin\al.py')) -or -not (Test-Path -LiteralPath $aktif)) { return 'yok' }
    $surum = (Get-Content -LiteralPath $aktif -TotalCount 1).Trim()
    $ortak = Join-Path $Kok "surumler\$surum\istemci\ortak.py"
    if ((Test-Path -LiteralPath $ortak) -and (Select-String -LiteralPath $ortak -Pattern 'def masa_gecmisini_tasi' -Quiet)) { return 'aday' }
    if ($surum -eq '3.6.0') { return 'resmi-3.6.0' }
    return "baska:$surum"
}

# ---------------------------------------------------------------- ön denetim (hiçbir şey yazılmaz)
function Show-OnDenetim {
    $satirlar = New-Object System.Collections.ArrayList
    $py = if ($Py) { (Invoke-Yerel $Py @('--version')).Cikti -join ' ' } else { 'YOK' }
    [void]$satirlar.Add("Python: $Py ($py)")
    $iscc = @("${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe", "$env:ProgramFiles\Inno Setup 6\ISCC.exe",
              "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe") | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
    [void]$satirlar.Add("ISCC: $(if ($iscc) { $iscc } else { 'YOK (derleme düşer)' })")
    $gh = Get-Command gh -ErrorAction SilentlyContinue
    [void]$satirlar.Add("gh: $(if ($gh) { $gh.Source } else { 'YOK (3.6.0 indirilmesi gerekirse düşer)' })")
    [void]$satirlar.Add("Depo: $Wt, derle.py var: $(Test-Path -LiteralPath (Join-Path $Kurulum 'yayin\derle.py')), yardımcı var: $(Test-Path -LiteralPath $Yardimci)")
    [void]$satirlar.Add("Kurulu ArthurLegal: $(Get-KuruluTur) ($Kok)")
    $o = Get-OncekiSecim
    if ($o) {
        [void]$satirlar.Add("Önceki seçim: sürüm $($o.Surum), modüller $($o.Moduller), kimlik $($o.Kimlik), asistan $($o.Asistan), arayüz $($o.Arayuz)")
    } else {
        [void]$satirlar.Add('Önceki seçim: YOK (kaldırma kaydı bulunamadı; sessiz yeniden kurulum seçimi bilemez)')
    }
    [void]$satirlar.Add("Eski yerde kayıt: $((Get-Kayitlar $Eski).Count) ($Eski)")
    [void]$satirlar.Add("Yeni yerde kayıt: $((Get-Kayitlar $Yeni).Count) ($Yeni, var: $(Test-Path -LiteralPath $Yeni))")
    [void]$satirlar.Add("UYAP klasörü var: $(Test-Path -LiteralPath $Uyap)")
    [void]$satirlar.Add("KALDIR.cmd var: $(Test-Path -LiteralPath (Join-Path $Kok 'KALDIR.cmd')), unins000.exe var: $(Test-Path -LiteralPath (Join-Path $Kok 'unins000.exe'))")
    [void]$satirlar.Add("Claude paketi: $(Test-Path -LiteralPath $ClaudePaketi), ChatGPT paketi: $(@(Get-ChildItem (Join-Path $env:LOCALAPPDATA 'Packages') -Filter 'OpenAI.Codex_*' -ErrorAction SilentlyContinue).Count -gt 0)")
    $disk = Get-PSDrive -Name ($env:LOCALAPPDATA.Substring(0, 1))
    [void]$satirlar.Add("Boş disk: $([math]::Round($disk.Free / 1GB, 1)) GB")
    [void]$satirlar.Add("Başlangıç adımı 4 için: kurulu tür aday mı: $((Get-KuruluTur) -eq 'aday'), önceki aday kurulum dosyası: $(if (Test-Path -LiteralPath $AdayKopya) { "var, sha256 $((Get-FileHash -LiteralPath $AdayKopya).Hash.ToLower())" } else { 'YOK' })")
    [void]$satirlar.Add("Rapor klasörü: $RaporDir (koşuda yazılır; önceki koşunun dosyaları onceki-<saat> altına taşınır), kanıt: $Kanit\<saat> (depoya girmez)")
    $satirlar | ForEach-Object { Write-Host $_ }
}

if ($YalnizDenetim) {
    Write-Host 'T078 Windows denemesi: ön denetim (hiçbir şey değiştirilmedi)'
    Show-OnDenetim
    exit 0
}

# ---------------------------------------------------------------- ayrık başlatma
if (-not $Ayrik) {
    New-Item -ItemType Directory -Force -Path $RaporDir | Out-Null
    if (Test-Path -LiteralPath $Kilit) {
        $eskiPid = (Get-Content -LiteralPath $Kilit -TotalCount 1)
        if ($eskiPid -and (Get-Process -Id $eskiPid -ErrorAction SilentlyContinue)) {
            Write-Host "Deneme zaten çalışıyor (süreç $eskiPid). Rapor: $RaporMd"
            exit 1
        }
    }
    $komut = "powershell.exe -NoProfile -NoExit -ExecutionPolicy Bypass -File `"$BetikYolu`" -Ayrik -BaslangicAdimi $BaslangicAdimi"
    $baslat = Join-Path $RaporDir 'baslat.cmd'
    [IO.File]::WriteAllText($baslat, "@echo off`r`n$komut`r`n", [Text.Encoding]::ASCII)
    $yontem = 'explorer'
    if ($BetikYolu -match '^[\x20-\x7E]+$') {
        # explorer'ın açtığı süreç Claude Desktop'un süreç ağacının (ve iş nesnesinin) dışındadır.
        Start-Process -FilePath "$env:WINDIR\explorer.exe" -ArgumentList "`"$baslat`""
        $bulundu = $false
        for ($i = 0; $i -lt 15 -and -not $bulundu; $i++) {
            Start-Sleep -Seconds 1
            $bulundu = @(Get-CimInstance Win32_Process -Filter "Name = 'powershell.exe'" |
                         Where-Object { $_.CommandLine -like "*t078_windows_denemesi.ps1*-Ayrik*" }).Count -gt 0
        }
    } else { $bulundu = $false }
    if (-not $bulundu) {
        $yontem = 'WMI'
        $r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $komut; CurrentDirectory = $PSScriptRoot }
        if ($r.ReturnValue -ne 0) { Write-Host "Ayrık pencere açılamadı (WMI $($r.ReturnValue))."; exit 1 }
    }
    Write-Host "T078 denemesi ayrık pencerede başladı ($yontem, başlangıç adımı $BaslangicAdimi). Claude Desktop kapanacak; bitince yeniden açılır."
    Write-Host "Rapor: $RaporMd"
    exit 0
}

# ================================================================= asıl koşu (ayrık pencere)
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms
$Host.UI.RawUI.WindowTitle = 'T078 Windows denemesi'
New-Item -ItemType Directory -Force -Path $RaporDir | Out-Null
[IO.File]::WriteAllText($Kilit, "$PID")
$Damga = Get-Date -Format 'yyyyMMdd-HHmmss'
# Önceki koşunun rapor, günlük ve görüntüleri ezilmesin: onceki-<saat> altına taşınır (aday kurulum dosyası yerinde kalır).
$OncekiKosu = ''
if (Test-Path -LiteralPath $RaporMd) {
    $OncekiKosu = Join-Path $RaporDir "onceki-$Damga"
    New-Item -ItemType Directory -Force -Path $OncekiKosu | Out-Null
    Get-ChildItem -LiteralPath $RaporDir -File | Where-Object { $_.Extension -in @('.md', '.txt', '.log', '.png') } |
        Move-Item -Destination $OncekiKosu -Force
}
$Yedek = Join-Path $env:USERPROFILE "ArthurLegal-masa-gecmisi-yedek\$Damga"
$script:Satirlar = New-Object System.Collections.ArrayList
$script:Notlar = New-Object System.Collections.ArrayList
$script:Ust = New-Object System.Collections.ArrayList
$script:Gercek = @()
$script:YedekTamam = $false
$script:DegisiklikBasladi = $false
$script:GeriKondu = $false
$script:IzinKapali = $false
$script:AdayExe = ''
$script:Onceki = $null
$script:PanoOzeti = $null
$script:Deneme = 0          # yeni yerde beklenen deneme kaydı (adım 2: 1, adım 3: 2, adım 4: 1)
$Baslangic = Get-Date

function Write-Gunluk([string]$Metin) {
    $s = (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + '  ' + $Metin
    [IO.File]::AppendAllText($GunlukDosyasi, $s + "`r`n", (New-Object Text.UTF8Encoding $false))
    Write-Host $s
}

function Write-RaporMd {
    $sb = New-Object Text.StringBuilder
    [void]$sb.AppendLine('# T078 Windows denemesi: masa geçmişi kaldırmaya dayanıklı')
    [void]$sb.AppendLine('')
    foreach ($u in $script:Ust) { [void]$sb.AppendLine("* $u") }
    [void]$sb.AppendLine('')
    [void]$sb.AppendLine('| Adım | Denetim | Beklenen | Ölçülen | Sonuç | Saat |')
    [void]$sb.AppendLine('|---|---|---|---|---|---|')
    foreach ($s in $script:Satirlar) {
        $hucre = @($s.Adim, $s.Ne, $s.Beklenen, $s.Olculen, $s.Sonuc, $s.Saat) | ForEach-Object { ("$_" -replace '\|', '/') -replace "`r?`n", ' ' }
        [void]$sb.AppendLine('| ' + ($hucre -join ' | ') + ' |')
    }
    $gecen = @($script:Satirlar | Where-Object { $_.Sonuc -eq 'GEÇTİ' }).Count
    $dusen = @($script:Satirlar | Where-Object { $_.Sonuc -eq 'DÜŞTÜ' -or $_.Sonuc -eq 'HATA' }).Count
    [void]$sb.AppendLine('')
    [void]$sb.AppendLine("Özet: $gecen geçti, $dusen düştü ya da hata, $(@($script:Satirlar).Count) satır.")
    if ($script:Notlar.Count) {
        [void]$sb.AppendLine('')
        [void]$sb.AppendLine('## Notlar')
        foreach ($n in $script:Notlar) { [void]$sb.AppendLine("* $n") }
    }
    [void]$sb.AppendLine('')
    [void]$sb.AppendLine("Günlük: $GunlukDosyasi")
    [IO.File]::WriteAllText($RaporMd, $sb.ToString(), (New-Object Text.UTF8Encoding $true))
}

function Add-Satir {
    param([string]$Adim, [string]$Ne, $Beklenen, $Olculen, [string]$Sonuc = '')
    if (-not $Sonuc) { $Sonuc = if ("$Beklenen" -eq "$Olculen") { 'GEÇTİ' } else { 'DÜŞTÜ' } }
    [void]$script:Satirlar.Add([pscustomobject]@{ Adim = $Adim; Ne = $Ne; Beklenen = "$Beklenen"; Olculen = "$Olculen";
                                                   Sonuc = $Sonuc; Saat = (Get-Date -Format 'HH:mm:ss') })
    Write-Gunluk "[$Adim] $Ne : beklenen $Beklenen, ölçülen $Olculen, $Sonuc"
    Write-RaporMd
}

function Add-Not([string]$Metin) { [void]$script:Notlar.Add($Metin); Write-Gunluk "Not: $Metin"; Write-RaporMd }

function Request-Ertug([string]$Cumle) {
    Write-Gunluk "Ertuğ'a: $Cumle"
    Write-Host ''
    Write-Host ">>> $Cumle" -ForegroundColor Yellow
    [void](Read-Host)
    Write-Gunluk "Ertuğ Enter'a bastı"
}

function Get-PanoGoruntusu {
    try {
        $img = Get-Clipboard -Format Image -ErrorAction Stop
        if ($null -eq $img) { return $null }
        $ms = New-Object IO.MemoryStream
        $img.Save($ms, [System.Drawing.Imaging.ImageFormat]::Png)
        $bayt = $ms.ToArray()
        $ozet = [BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash($bayt))
        return [pscustomobject]@{ Ozet = $ozet; Bayt = $bayt }
    } catch { return $null }
}

function Save-PanoGoruntusu([string]$Ad) {
    $p = Get-PanoGoruntusu
    if ($null -eq $p -or $p.Ozet -eq $script:PanoOzeti) { Add-Not "Görüntü yok: $Ad (panoda yeni görüntü bulunamadı)"; return '' }
    $script:PanoOzeti = $p.Ozet
    $yol = Join-Path $RaporDir "$Ad.png"
    [IO.File]::WriteAllBytes($yol, $p.Bayt)
    Write-Gunluk "Görüntü kaydedildi: $yol"
    return $yol
}

function Invoke-Yardimci([string[]]$Argumanlar) {
    $r = Invoke-Yerel $Py (@('-B', $Yardimci) + $Argumanlar)
    $son = $r.Cikti | Where-Object { $_ -match '^\s*\{' } | Select-Object -Last 1
    if (-not $son) { throw "yardımcı çıktı vermedi ($($Argumanlar[0])): $($r.Cikti -join ' ')" }
    $j = $son | ConvertFrom-Json
    if ($r.Kod -ne 0 -or $j.hata) { throw "yardımcı ($($Argumanlar[0])): $($j.hata)" }
    return $j
}

function Close-Uygulamalar {
    <# Claude Desktop, ChatGPT ve kurulum kökünden çalışan her süreç (masa sunucusu, güncelleyici, Tapu) kapanır:
       kaldırıcı ve KALDIR.cmd kullanılan dosyayı silemez. Önce pencere kapatma, 5 sn sonra zorla. #>
    $uyg = @(Get-Process -ErrorAction SilentlyContinue | Where-Object {
        $_.Id -ne $PID -and $_.Path -and ($_.Path -like '*\WindowsApps\Claude_*' -or $_.Path -like '*\AnthropicClaude\*' -or
                                          $_.Path -like '*\WindowsApps\OpenAI.Codex_*') })
    $al = @(Get-CimInstance Win32_Process | Where-Object {
        $_.ProcessId -ne $PID -and (($_.ExecutablePath -and $_.ExecutablePath -like "$Kok\*") -or
                                    ($_.CommandLine -and $_.CommandLine -like "*$Kok\*")) } | ForEach-Object { $_.ProcessId })
    foreach ($p in $uyg) { try { [void]$p.CloseMainWindow() } catch { } }
    if ($uyg.Count) { Start-Sleep -Seconds 5 }
    $kalan = @($uyg | ForEach-Object { Get-Process -Id $_.Id -ErrorAction SilentlyContinue }) + @($al | ForEach-Object { Get-Process -Id $_ -ErrorAction SilentlyContinue })
    foreach ($p in $kalan) { try { Stop-Process -Id $p.Id -Force -ErrorAction Stop } catch { } }
    if ($uyg.Count -or $al.Count) { Write-Gunluk "Kapatıldı: $($uyg.Count) uygulama süreci, $($al.Count) ArthurLegal süreci" ; Start-Sleep -Seconds 2 }
}

function Start-Uygulama([string]$Kimlik) {
    Start-Process -FilePath "$env:WINDIR\explorer.exe" -ArgumentList "shell:AppsFolder\$Kimlik"
    Write-Gunluk "Açıldı: $Kimlik"
}

function Get-LogMetni([string]$Yol, [int]$Saniye = 30) {
    <# Günlüğü paylaşımlı açar (yazan süreç kapatmamış olsa da okunur); açılamazsa sınırlı süre yeniden dener. #>
    if (-not (Test-Path -LiteralPath $Yol)) { return '' }
    $son = ''
    for ($i = 0; $i -le $Saniye; $i++) {
        try {
            $fs = New-Object IO.FileStream($Yol, [IO.FileMode]::Open, [IO.FileAccess]::Read, ([IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete))
            try {
                $sr = New-Object IO.StreamReader($fs, (New-Object Text.UTF8Encoding $false), $true)
                return $sr.ReadToEnd()
            } finally { $fs.Dispose() }
        } catch {
            $son = $_.Exception.Message
            Start-Sleep -Seconds 1
        }
    }
    throw "günlük $Saniye sn içinde okunamadı: $Yol ($son)"
}

function Get-KaldiriciSurecleri {
    <# Inno 6.7 kaldırıcısı: ilk evre unins000.exe, ikinci evre %TEMP%\is-*-uninstall.tmp\_unins.tmp (koşu 1 günlüğü,
       "Current Uninstall EXE"); eski sürümler _iu*.tmp. Ad ya da yol tutan her süreç sayılır. #>
    return @(Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object {
        $_.ProcessId -ne $PID -and ($_.Name -like 'unins0*' -or $_.Name -like '_unins*' -or $_.Name -like '_iu*' -or
                                    ($_.ExecutablePath -and $_.ExecutablePath -like '*\is-*-uninstall.tmp\*')) })
}

function Wait-KaldiriciBitti([datetime]$Bitis) {
    <# Bütün kaldırıcı süreçleri art arda 3 sn görünmeyene kadar bekler; görülen süreç adlarını da döndürür. #>
    $bos = 0; $gorulen = @{}
    while ((Get-Date) -lt $Bitis) {
        $s = Get-KaldiriciSurecleri
        foreach ($p in $s) { $gorulen[$p.Name] = $true }
        if ($s.Count -eq 0) { $bos++; if ($bos -ge 3) { break } } else { $bos = 0 }
        Start-Sleep -Seconds 1
    }
    return [pscustomobject]@{ Bitti = ($bos -ge 3); Gorulen = (@($gorulen.Keys) -join ', ') }
}

function Wait-KokGitti([int]$Saniye = 30) {
    for ($i = 0; $i -lt $Saniye; $i++) { if (-not (Test-Path -LiteralPath $Kok)) { return $true }; Start-Sleep -Seconds 1 }
    return -not (Test-Path -LiteralPath $Kok)
}

function Test-KokDuruyor([int]$Saniye, [string]$Adim) {
    <# Kurulum klasörü $Saniye sn içinde gitmezse kalan dosyaları ve klasörü tutan süreçleri nota yazar. #>
    if (Wait-KokGitti $Saniye) { return $false }
    $kalan = @(Get-ChildItem -LiteralPath $Kok -Recurse -File -Force -ErrorAction SilentlyContinue | Select-Object -First 8 |
               ForEach-Object { $_.FullName.Substring($Kok.Length + 1) })
    $surec = @(Get-CimInstance Win32_Process | Where-Object {
        ($_.ExecutablePath -and $_.ExecutablePath -like "$Kok\*") -or ($_.CommandLine -and $_.CommandLine -like "*$Kok\*") } |
        ForEach-Object { "$($_.Name) ($($_.ProcessId))" })
    Add-Not "Adım $Adim`: kurulum klasörü $Saniye sn sonra duruyor; kalan dosyalar (ilk 8): $($kalan -join ', '); klasörün içinden çalışan süreç: $(if ($surec.Count) { $surec -join ', ' } else { 'yok' })"
    return $true
}

function Install-Aday([string]$Exe, [string]$LogAdi, [string]$Adim) {
    Close-Uygulamalar
    $log = Join-Path $RaporDir $LogAdi
    $arg = @('/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART', '/LANG=tr', "/MODULLER=$($script:Onceki.Moduller)",
             "/ASISTAN=$($script:Onceki.Asistan)", "/ARAYUZ=$($script:Onceki.Arayuz)", "/LOG=`"$log`"")
    if ($script:Onceki.Kimlik) { $arg += "/KIMLIK=$($script:Onceki.Kimlik)" }
    $bas = Get-Date
    Write-Gunluk "Kurulum başlıyor: $Exe (sessiz, $LogAdi)"
    $p = Start-Process -FilePath $Exe -ArgumentList $arg -PassThru
    $null = $p.Handle
    $p.WaitForExit()
    $sure = [int]((Get-Date) - $bas).TotalSeconds
    Add-Satir $Adim "sessiz kurulum çıkış kodu ($LogAdi, $sure sn)" 0 $p.ExitCode
    if ($p.ExitCode -ne 0 -or -not (Test-Path -LiteralPath (Join-Path $Kok 'bin\al.py'))) { throw "kurulum başarısız ($LogAdi, kod $($p.ExitCode))" }
}

function Invoke-Kaldirici([string]$Log, [string[]]$Argumanlar, [int]$Dakika) {
    <# Etkileşimli ve sessiz kaldırma aynı yoldan: süreçlerin hepsi bitene, günlük "Log closed." yazana kadar
       beklenir; günlüğün metni döner. #>
    $unins = Join-Path $Kok 'unins000.exe'
    if (-not (Test-Path -LiteralPath $unins)) { throw "kaldırıcı yok: $unins" }
    Close-Uygulamalar   # Ertuğ'u beklerken yeniden açılan bir süreç dosya tutmasın (koşu 1: runtime\*.pyd silinemedi, 5)
    $arg = @($Argumanlar) + "/LOG=`"$Log`""
    Write-Gunluk "Kaldırıcı başlıyor: $($arg -join ' ')"
    $bas = Get-Date
    $p = Start-Process -FilePath $unins -ArgumentList $arg -PassThru
    $null = $p.Handle
    Start-Sleep -Seconds 2
    $w = Wait-KaldiriciBitti ($bas.AddMinutes($Dakika))
    if (-not $w.Bitti) { throw "kaldırıcı $Dakika dakikada bitmedi (görülen süreçler: $($w.Gorulen))" }
    $metin = ''
    $bitis = (Get-Date).AddSeconds(30)
    do {
        $metin = Get-LogMetni $Log
        if ($metin -match 'Log closed\.') { break }
        Start-Sleep -Seconds 1
    } while ((Get-Date) -lt $bitis)
    $kapandi = $metin -match 'Log closed\.'
    Write-Gunluk "Kaldırıcı bitti ($([int]((Get-Date) - $bas).TotalSeconds) sn; görülen süreçler: $($w.Gorulen); günlük kapandı: $kapandi)"
    if (-not $kapandi) { Add-Not "Kaldırıcı günlüğü 30 sn içinde 'Log closed.' yazmadı: $Log (okunan kadarıyla denetlendi)" }
    return $metin
}

function Invoke-KaldirCmd([string]$Ad, [switch]$Etkilesimli) {
    $cmd = Join-Path $Kok 'KALDIR.cmd'
    if (-not (Test-Path -LiteralPath $cmd)) { throw "KALDIR.cmd yok: $cmd" }
    Close-Uygulamalar
    if ($Etkilesimli) {
        $p = Start-Process -FilePath "$env:WINDIR\System32\cmd.exe" -ArgumentList '/c', "`"$cmd`"" -PassThru
        $null = $p.Handle
        $p.WaitForExit()
        Wait-KaldirCmdArtigi $Ad
        return [pscustomobject]@{ Kod = $p.ExitCode; Cikti = '' }
    }
    # Konsolsuz: girdi boş satırlar (pause geçer, kur soruyu sormaz: stdin konsol değil), çıktı dosyaya.
    $girdi = Join-Path $RaporDir 'bos-girdi.txt'
    [IO.File]::WriteAllText($girdi, "`r`n`r`n`r`n`r`n")
    $out = Join-Path $RaporDir "$Ad.out.txt"
    $err = Join-Path $RaporDir "$Ad.err.txt"
    $p = Start-Process -FilePath "$env:WINDIR\System32\cmd.exe" -ArgumentList '/c', "`"$cmd`"" -NoNewWindow -PassThru `
        -RedirectStandardInput $girdi -RedirectStandardOutput $out -RedirectStandardError $err
    $null = $p.Handle
    $p.WaitForExit()
    Wait-KaldirCmdArtigi $Ad
    return [pscustomobject]@{ Kod = $p.ExitCode; Cikti = (Get-LogMetni $out) + (Get-LogMetni $err) }
}

function Wait-KaldirCmdArtigi([string]$Ad) {
    <# KALDIR.cmd bir kaldırıcı süreci bıraktıysa onun da bitmesi beklenir (en çok 5 dk). #>
    $w = Wait-KaldiriciBitti ((Get-Date).AddMinutes(5))
    if ($w.Gorulen) { Write-Gunluk "$Ad`: KALDIR.cmd sonrası kaldırıcı süreçleri beklendi ($($w.Gorulen), bitti: $($w.Bitti))" }
    if (-not $w.Bitti) { Add-Not "$Ad`: KALDIR.cmd sonrası kaldırıcı süreci 5 dk içinde bitmedi ($($w.Gorulen))" }
}

function Get-Resmi360Kurulumu {
    <# Kurulu resmî 3.6.0 yoksa yayından indirir (boyut, tahmini süre, bitişte boyut denetimi). #>
    $hedefDir = Join-Path $RaporDir 'v3.6.0'
    New-Item -ItemType Directory -Force -Path $hedefDir | Out-Null
    $r = Invoke-Yerel 'gh' @('release', 'view', 'v3.6.0', '-R', 'beerbottle90/ArthurLegal', '--json', 'assets', '--jq',
                             '.assets[] | select(.name=="ArthurLegal-Kurulum.exe") | .size')
    $boyut = [int64](($r.Cikti | Where-Object { $_ -match '^\d+$' } | Select-Object -First 1))
    if (-not $boyut) { throw "v3.6.0 kurulumunun boyutu okunamadı: $($r.Cikti -join ' ')" }
    $tahmin = [math]::Max(5, [math]::Ceiling($boyut / 2MB))
    Add-Not ("İndirme: ArthurLegal-Kurulum.exe (v3.6.0), {0:N1} MB, tahmini {1} sn (2 MB/sn varsayımı), tahmini bitiş {2}" -f ($boyut / 1MB), $tahmin, (Get-Date).AddSeconds($tahmin).ToString('HH:mm:ss'))
    $bas = Get-Date
    $r = Invoke-Yerel 'gh' @('release', 'download', 'v3.6.0', '-R', 'beerbottle90/ArthurLegal', '-p', 'ArthurLegal-Kurulum.exe', '-D', $hedefDir, '--clobber')
    $dosya = Join-Path $hedefDir 'ArthurLegal-Kurulum.exe'
    $olculen = if (Test-Path -LiteralPath $dosya) { (Get-Item -LiteralPath $dosya).Length } else { 0 }
    Add-Satir '2' "v3.6.0 kurulumu indirildi (bayt; süre $([int]((Get-Date) - $bas).TotalSeconds) sn)" $boyut $olculen
    if ($olculen -ne $boyut) { throw "v3.6.0 indirmesi eksik: $($r.Cikti -join ' ')" }
    return $dosya
}

function Restore-Gercek {
    <# Deneme kayıtlarını siler, gerçek geçmişi yedekten ürünün kendi taşımasıyla (dizin birleşir) yeni yere koyar. #>
    if ($script:GeriKondu -or -not $script:YedekTamam) { return }
    if (Test-Path -LiteralPath $Yeni) {
        $s = Invoke-Yardimci @('sil', '--klasor', $Yeni, '--baslik-onek', $Onek)
        Add-Satir '12' "deneme kayıtları silindi (başlığı '$Onek' ile başlayan)" 'hepsi' "$($s.sayi) silindi" 'BİLGİ'
    }
    $sahne = Join-Path $RaporDir 'geri-yukle'
    if (Test-Path -LiteralPath $sahne) { Remove-Item -LiteralPath $sahne -Recurse -Force }
    New-Item -ItemType Directory -Path $sahne | Out-Null
    foreach ($ad in @('eski', 'yeni')) {   # aynı kimlik iki yedekte varsa yeni yerdeki kalır (ürünün kuralı)
        $d = Join-Path $Yedek $ad
        if (Test-Path -LiteralPath $d) {
            Get-ChildItem -LiteralPath $d -File | Where-Object { $_.Name -match $KayitDeseni } | Copy-Item -Destination $sahne -Force
        }
    }
    if ((Get-Kayitlar $sahne).Count) {
        $r = Invoke-Yardimci @('geri-yukle', '--kaynak', $sahne)
        Add-Satir '12' 'geri koyma: taşınamayan kayıt' 0 $r.sonuc.kalan
    }
    $son = Get-Kayitlar $Yeni
    $bulunan = @($script:Gercek | Where-Object { $son -contains $_ }).Count
    Add-Satir '12' 'gerçek kayıtlar yeni yerde (yedekle karşılaştırma)' $script:Gercek.Count $bulunan
    $kalanDeneme = @($son | Where-Object {
        try { ([IO.File]::ReadAllText((Join-Path $Yeni "$_.json")) | ConvertFrom-Json).baslik -like "$Onek*" } catch { $false } }).Count
    Add-Satir '12' 'deneme kaydı kalmadı' 0 $kalanDeneme
    $script:GeriKondu = $true
}

# ---------------------------------------------------------------- adımlar
function Invoke-Adim0 {
    if (-not $Py) { throw 'Python bulunamadı' }
    $script:Onceki = Get-OncekiSecim
    if (-not $script:Onceki -or -not $script:Onceki.Moduller) { throw 'önceki kurulum seçimi okunamadı (kaldırma kaydı yok); sessiz yeniden kurulum seçimi bilemez' }
    Add-Not "Önceki seçim (sessiz kurulumlarda açıkça verilir): modüller $($script:Onceki.Moduller), kimlik $($script:Onceki.Kimlik), asistan $($script:Onceki.Asistan), arayüz $($script:Onceki.Arayuz)"
    New-Item -ItemType Directory -Force -Path $Yedek | Out-Null
    $tum = @()
    foreach ($c in @(@{ Ad = 'eski'; Yol = $Eski }, @{ Ad = 'yeni'; Yol = $Yeni })) {
        $hedef = Join-Path $Yedek $c.Ad
        $kaynak = Get-Kayitlar $c.Yol
        if (Test-Path -LiteralPath $c.Yol) {
            New-Item -ItemType Directory -Force -Path $hedef | Out-Null
            Get-ChildItem -LiteralPath $c.Yol -Force | Copy-Item -Destination $hedef -Recurse -Force
        }
        $yedekK = Get-Kayitlar $hedef
        foreach ($k in $kaynak) {
            if ((Get-FileHash -LiteralPath (Join-Path $c.Yol "$k.json")).Hash -ne (Get-FileHash -LiteralPath (Join-Path $hedef "$k.json")).Hash) {
                throw "yedek doğrulanamadı: $($c.Ad) $k"
            }
        }
        Add-Satir '0' "gerçek geçmiş yedeklendi, bayt eşit ($($c.Ad) yer: $($c.Yol))" $kaynak.Count $yedekK.Count
        $tum += $kaynak
    }
    $script:Gercek = @($tum | Sort-Object -Unique)
    $script:YedekTamam = $true
    [void]$script:Ust.Add("Yedek (silinmez): $Yedek; gerçek kayıt sayısı $($script:Gercek.Count)")
    Write-RaporMd
}

function Invoke-Adim1 {
    $log = Join-Path $RaporDir 'derle.txt'
    Write-Gunluk 'Derleme başlıyor (python yayin\derle.py); birkaç dakika sürebilir'
    $bas = Get-Date
    $eskiKodlama = $env:PYTHONIOENCODING
    $env:PYTHONIOENCODING = 'utf-8'
    Push-Location $Kurulum
    try { $r = Invoke-Yerel $Py @('yayin\derle.py') } finally { Pop-Location; $env:PYTHONIOENCODING = $eskiKodlama }
    [IO.File]::WriteAllLines($log, [string[]]$r.Cikti, (New-Object Text.UTF8Encoding $false))
    Add-Satir '1' "derle.py çıkış kodu ($([int]((Get-Date) - $bas).TotalSeconds) sn, çıktı derle.txt)" 0 $r.Kod
    if ($r.Kod -ne 0) { throw 'derleme düştü' }
    $exe = Get-ChildItem -LiteralPath (Join-Path $Kurulum 'yayin\cikti') -Filter '*.exe' | Where-Object { $_.LastWriteTime -ge $bas } |
           Sort-Object LastWriteTime -Descending | Select-Object -First 1
    Add-Satir '1' 'kurulum dosyası üretildi' 'var' $(if ($exe) { 'var' } else { 'yok' })
    if (-not $exe) { throw 'derleme kurulum dosyası üretmedi' }
    $script:AdayExe = $AdayKopya
    Copy-Item -LiteralPath $exe.FullName -Destination $script:AdayExe -Force
    $sha = (Get-FileHash -LiteralPath $script:AdayExe).Hash.ToLower()
    [void]$script:Ust.Add("Aday kurulum: $($exe.Name), $([math]::Round($exe.Length / 1MB, 1)) MB, sha256 $sha")
    Write-RaporMd
}

function Invoke-Adim2 {
    $tur = Get-KuruluTur
    if ($tur -ne 'resmi-3.6.0') {
        Add-Not "Kurulu sürüm resmî 3.6.0 değil ($tur): yayından indirilip kurulur"
        $resmi = Get-Resmi360Kurulumu
        $script:DegisiklikBasladi = $true
        Install-Aday $resmi 'kur-0-resmi-3.6.0.log' '2'
        Add-Satir '2' 'resmî 3.6.0 kurulu' 'resmi-3.6.0' (Get-KuruluTur)
    }
    $script:DegisiklikBasladi = $true
    $once = (Get-Kayitlar $Eski).Count
    $j = Invoke-Yardimci @('yaz', '--kok', $Kok, '--soru', "$Onek 1 (3.6.0 masasi)")
    $script:Deneme += 1
    Add-Satir '2' '3.6.0 masası eski yere yazdı (eski yerde kayıt)' ($once + 1) (Get-Kayitlar $Eski).Count
    $beklenen = @(($script:Gercek + (Get-Kayitlar $Eski)) | Sort-Object -Unique)
    Install-Aday $script:AdayExe 'kur-1-gecis.log' '2'
    Add-Satir '2' 'aday kurulu (T078 kodu)' 'aday' (Get-KuruluTur)
    Add-Satir '2' 'eski yer (kurulum kökü\veri\masa-gecmisi) kurulumdan sonra var mı' 'False' (Test-Path -LiteralPath $Eski)
    $yeni = Get-Kayitlar $Yeni
    Add-Satir '2' 'eski ve gerçek kayıtlar yeni yerde' $beklenen.Count @($beklenen | Where-Object { $yeni -contains $_ }).Count
}

function Invoke-Adim3 {
    $j = Invoke-Yardimci @('yaz', '--kok', $Kok, '--soru', "$Onek 2 (masa)", '--soru', "$Onek 3 (masa)")
    $script:Deneme += 2
    $deneme = @($j.liste | Where-Object { $_.baslik -like "$Onek*" }).Count
    Add-Satir '3' 'Geçmiş listesinde (al_gecmis) deneme kaydı' $script:Deneme $deneme
    $ids = @($j.liste | ForEach-Object { $_.id })
    Add-Satir '3' 'Geçmiş listesinde gerçek kayıtlar' $script:Gercek.Count @($script:Gercek | Where-Object { $ids -contains $_ }).Count
    Add-Satir '3' 'kayıtlar yalnız yeni yerde (eski yer yok)' 'False' (Test-Path -LiteralPath $Eski)

    $once = Get-Kayitlar $Yeni
    Start-Uygulama $ClaudeUygulama
    Request-Ertug "Claude Desktop açıldı: ArthurLegal masasına kısa bir soru sorun, cevap gelince masanın Geçmiş ekranının görüntüsünü Win+Shift+S ile alın ve Enter'a basın."
    $g = Save-PanoGoruntusu 'adim3-claude-gecmis'
    Add-Satir '3' 'Claude Geçmiş ekranı görüntüsü' 'var' $(if ($g) { 'var' } else { 'yok' }) $(if ($g) { 'GEÇTİ' } else { 'ELLE' })
    $sonra = Get-Kayitlar $Yeni
    $yeniKayit = @($sonra | Where-Object { $once -notcontains $_ })
    # Yönlenme ancak iki biçimde olur: Claude paketinin ArthurLegal program yolu altında bir masa-gecmisi ya da paketin
    # herhangi bir yerinde bu koşu başladıktan sonra yazılmış bir kayıt. Öncekiler sayılmaz (koşu 1: T084 kurtarma
    # kopyası LocalCache\Local\ArthurLegal-kurtarma\masa-gecmisi yanlış alarm verdi).
    $paket = @()
    if (Test-Path -LiteralPath $ClaudePaketi) {
        $programYolu = Join-Path $ClaudePaketi 'LocalCache\Local\Programs\ArthurLegal'
        $tum = @(Get-ChildItem -LiteralPath $ClaudePaketi -Recurse -Directory -Depth 6 -Filter 'masa-gecmisi' -ErrorAction SilentlyContinue)
        foreach ($d in $tum) {
            $yeniYazilan = @(Get-ChildItem -LiteralPath $d.FullName -File -ErrorAction SilentlyContinue |
                             Where-Object { $_.Name -match $KayitDeseni -and $_.LastWriteTime -ge $Baslangic }).Count
            if ($d.FullName -like "$programYolu\*" -or $yeniYazilan -gt 0) { $paket += $d }
            else { Add-Not "Adım 9: sayılmadı (ArthurLegal program yolu dışında, koşudan önce yazılmış): $($d.FullName)" }
        }
    }
    if ($yeniKayit.Count -ge 1) {
        Add-Satir '9' "MSIX: Claude Desktop'un sunucusunun kaydı ev klasöründe ($($yeniKayit -join ', '))" 'en az 1' $yeniKayit.Count 'GEÇTİ'
    } elseif ($paket.Count) {
        Add-Satir '9' 'MSIX: kayıt Claude paketinin klasörüne yönlendi' 'ev klasöründe' ($paket[0].FullName) 'DÜŞTÜ'
    } else {
        Add-Satir '9' 'MSIX: Claude Desktop yeni kayıt yazmadı (soru sorulmadı mı?)' 'en az 1' 0 'ÖLÇÜLEMEDİ'
    }
    Add-Satir '9' "Claude paketinde masa-gecmisi klasörü" 0 $paket.Count

    if ($script:Onceki.Asistan -in @('chatgpt', 'ikisi') -and @(Get-ChildItem (Join-Path $env:LOCALAPPDATA 'Packages') -Filter 'OpenAI.Codex_*' -ErrorAction SilentlyContinue).Count) {
        Start-Uygulama $ChatGPTUygulama
        Request-Ertug "ChatGPT açıldı: ArthurLegal masasının Geçmiş ekranını açın, görüntüsünü Win+Shift+S ile alın ve Enter'a basın."
        $g = Save-PanoGoruntusu 'adim3-chatgpt-gecmis'
        Add-Satir '3' 'ChatGPT Geçmiş ekranı görüntüsü' 'var' $(if ($g) { 'var' } else { 'yok' }) $(if ($g) { 'GEÇTİ' } else { 'ELLE' })
    } else {
        Add-Not 'ChatGPT seçili değil ya da kurulu değil: ChatGPT görüntüsü alınmadı'
    }
}

function Invoke-Atlama {
    <# -BaslangicAdimi 4: derleme, 3.6.0'dan geçiş ve masa kayıtları önceki koşuda ölçüldü; aday kurulu kalır. #>
    $tur = Get-KuruluTur
    Add-Satir '1-3' 'başlangıç adımı 4: kurulu sürüm aday (resmî 3.6.0 yeniden kurulmaz, A96 sapma 5)' 'aday' $tur
    if ($tur -ne 'aday') { throw "kurulu sürüm aday değil ($tur): -BaslangicAdimi 4 koşamaz" }
    if (-not (Test-Path -LiteralPath $AdayKopya)) { throw "önceki koşunun aday kurulum dosyası yok: $AdayKopya" }
    $script:AdayExe = $AdayKopya
    $script:DegisiklikBasladi = $true
    $sha = (Get-FileHash -LiteralPath $script:AdayExe).Hash.ToLower()
    [void]$script:Ust.Add("Başlangıç adımı 4; aday kurulum (önceki koşudan): $script:AdayExe, sha256 $sha")
    Add-Not "Adım 1, 2, 3 ve 9 koşmadı: ölçümleri önceki koşunun raporunda$(if ($OncekiKosu) { " ($OncekiKosu\rapor.md)" })"
}

function Invoke-Adim4 {
    Close-Uygulamalar
    $j = Invoke-Yardimci @('eski-yaz', '--klasor', $Eski, '--baslik', "$Onek 4 (kaldirma aninda eski yerde)")
    $script:Deneme += 1
    Add-Satir '4' 'kaldırma anında eski yerde kayıt' 1 (Get-Kayitlar $Eski).Count
    $once = (Get-Kayitlar $Yeni).Count
    $log = Join-Path $RaporDir 'al-kaldir-1.log'
    Request-Ertug "Kaldırma penceresinde önce Evet'e basın, 'Masa geçmişi de silinsin mi?' sorusunun görüntüsünü Win+Shift+S ile alıp Hayır'a basın, en sonda Tamam'a basın; hazırsanız şimdi Enter'a basın."
    $metin = Invoke-Kaldirici $log @() 30
    $g = Save-PanoGoruntusu 'adim4-gecmis-sorusu'
    Add-Satir '4' "'Masa geçmişi de silinsin mi?' penceresi görüntüsü" 'var' $(if ($g) { 'var' } else { 'yok' }) $(if ($g) { 'GEÇTİ' } else { 'ELLE' })
    Add-Satir '4' 'kurulum klasörü duruyor mu' 'False' (Test-KokDuruyor 30 '4')
    Add-Satir '4' 'yeni yerde kayıt (önceki + kaldırma anında taşınan)' ($once + 1) (Get-Kayitlar $Yeni).Count
    Add-Satir '4' 'kaldırıcı günlüğü: soru cevabı (0 = Hayır)' 0 $(if ($metin -match 'silinsin mi: (\d)') { $Matches[1] } else { 'satır yok' })
    Add-Satir '4' 'kaldırıcı günlüğü: kur --gecmisi-tasi çıkış kodu' 0 $(if ($metin -match 'gecmisi-tasi .{1,16}kodu (-?\d+)') { $Matches[1] } else { 'satır yok' })
}

function Invoke-Adim5 {
    Install-Aday $script:AdayExe 'kur-2-yeniden.log' '5'
    $j = Invoke-Yardimci @('liste', '--kok', $Kok)
    Add-Satir '5' 'yeniden kurulumdan sonra Geçmiş listesinde deneme kaydı' $script:Deneme @($j.liste | Where-Object { $_.baslik -like "$Onek*" }).Count
    $ids = @($j.liste | ForEach-Object { $_.id })
    Add-Satir '5' 'yeniden kurulumdan sonra Geçmiş listesinde gerçek kayıtlar' $script:Gercek.Count @($script:Gercek | Where-Object { $ids -contains $_ }).Count
    Start-Uygulama $ClaudeUygulama
    Request-Ertug "Yeniden kurulumdan sonra Claude Desktop'ta ArthurLegal masasının Geçmiş ekranını açın, görüntüsünü Win+Shift+S ile alın ve Enter'a basın."
    $g = Save-PanoGoruntusu 'adim5-claude-gecmis'
    Add-Satir '5' 'Claude Geçmiş ekranı görüntüsü (yeniden kurulumdan sonra)' 'var' $(if ($g) { 'var' } else { 'yok' }) $(if ($g) { 'GEÇTİ' } else { 'ELLE' })
    if ($script:Onceki.Asistan -in @('chatgpt', 'ikisi') -and @(Get-ChildItem (Join-Path $env:LOCALAPPDATA 'Packages') -Filter 'OpenAI.Codex_*' -ErrorAction SilentlyContinue).Count) {
        Start-Uygulama $ChatGPTUygulama
        Request-Ertug "Yeniden kurulumdan sonra ChatGPT'de ArthurLegal masasının Geçmiş ekranını açın, görüntüsünü Win+Shift+S ile alın ve Enter'a basın (ChatGPT açılmıyorsa ya da kullanım sınırı doluysa yalnız Enter: ELLE yazılır)."
        $g = Save-PanoGoruntusu 'adim5-chatgpt-gecmis'
        Add-Satir '5' 'ChatGPT Geçmiş ekranı görüntüsü (yeniden kurulumdan sonra)' 'var' $(if ($g) { 'var' } else { 'yok' }) $(if ($g) { 'GEÇTİ' } else { 'ELLE' })
    }
}

function Invoke-Adim6 {
    Close-Uygulamalar
    $once = (Get-Kayitlar $Yeni).Count
    $log = Join-Path $RaporDir 'al-kaldir-2.log'
    $metin = Invoke-Kaldirici $log @('/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART') 15
    Add-Satir '6' 'sessiz kaldırma: kurulum klasörü duruyor mu' 'False' (Test-KokDuruyor 30 '6')
    Add-Satir '6' 'sessiz kaldırma: yeni yerde kayıt aynı' $once (Get-Kayitlar $Yeni).Count
    Add-Satir '6' 'sessiz kaldırma günlüğü: soru sorulmadı (0)' 0 $(if ($metin -match 'silinsin mi: (\d)') { $Matches[1] } else { 'satır yok' })
    Install-Aday $script:AdayExe 'kur-3-yeniden.log' '6'
}

function Invoke-Adim7 {
    Close-Uygulamalar
    $uyapOnce = Test-Path -LiteralPath $Uyap
    $log = Join-Path $RaporDir 'al-kaldir-3.log'
    Request-Ertug "Kaldırma penceresinde önce Evet'e, 'Masa geçmişi de silinsin mi?' sorusunda bu kez Evet'e, en sonda Tamam'a basın; hazırsanız şimdi Enter'a basın."
    $metin = Invoke-Kaldirici $log @() 30
    Add-Satir '7' 'Evet: kurulum klasörü duruyor mu' 'False' (Test-KokDuruyor 30 '7')
    Add-Satir '7' 'Evet: masa geçmişi klasörü var mı' 'False' (Test-Path -LiteralPath $Yeni)
    Add-Satir '7' 'Evet: .arthurlegal\uyap önceki gibi' $uyapOnce (Test-Path -LiteralPath $Uyap)
    Add-Satir '7' 'kaldırıcı günlüğü: soru cevabı (1 = Evet)' 1 $(if ($metin -match 'silinsin mi: (\d)') { $Matches[1] } else { 'satır yok' })
    Add-Satir '7' 'kaldırıcı günlüğü: geçmiş silindi satırı' 'var' $(if ($metin -match 'silindi \(kullan') { 'var' } else { 'yok' })
    Install-Aday $script:AdayExe 'kur-4-yeniden.log' '7'
}

function Invoke-Adim8 {
    $j = Invoke-Yardimci @('yaz', '--kok', $Kok, '--soru', "$Onek 5 (KALDIR.cmd)", '--soru', "$Onek 6 (KALDIR.cmd)")
    Add-Satir '8' 'yeni yerde kayıt (Evet yolundan sonra iki yeni)' 2 (Get-Kayitlar $Yeni).Count
    Close-Uygulamalar
    Request-Ertug "Açılacak siyah pencerede 'Masa geçmişi de silinsin mi?' sorusu çıkınca yalnız Enter'a basın (geçmiş kalsın); hazırsanız şimdi Enter'a basın."
    $r = Invoke-KaldirCmd 'kaldir-cmd-8' -Etkilesimli
    Add-Satir '8' 'KALDIR.cmd çıkış kodu' 0 $r.Kod
    Add-Satir '8' 'KALDIR.cmd: kurulum klasörü duruyor mu' 'False' (Test-KokDuruyor 60 '8')
    Add-Satir '8' 'KALDIR.cmd: yeni yerde kayıt kaldı' 2 (Get-Kayitlar $Yeni).Count
    Install-Aday $script:AdayExe 'kur-5-yeniden.log' '8'
}

function New-SahteEskiKayit([string]$Ek, [string]$Etiket) {
    $kaynak = Get-ChildItem -LiteralPath $Yeni -File | Where-Object { $_.Name -match $KayitDeseni } |
              Where-Object { try { ([IO.File]::ReadAllText($_.FullName) | ConvertFrom-Json).baslik -like "$Onek*" } catch { $false } } |
              Select-Object -First 1
    if (-not $kaynak) { throw 'sahte eski kayıt için kaynak deneme kaydı bulunamadı' }
    $kimlik = (Get-Date -Format 'yyyyMMdd-HHmmss') + '-' + $Ek
    [void](Invoke-Yardimci @('sahte-eski', '--kaynak', $kaynak.FullName, '--hedef', $Eski, '--kimlik', $kimlik, '--baslik', "$Onek sahte ($Etiket)"))
    return $kimlik
}

function Invoke-Adim10 {
    Close-Uygulamalar
    $kimlik = New-SahteEskiKayit 'abcdef' 'F4'
    $sahte = Join-Path $Eski "$kimlik.json"
    $al = Join-Path $Kok 'bin\al.py'
    Add-Satir '10' 'F4: eski yerde sahte kayıt' 'True' (Test-Path -LiteralPath $sahte)
    $kullanici = "$env:USERDOMAIN\$env:USERNAME"
    $r = Invoke-Yerel 'icacls' @($Yeni, '/deny', "${kullanici}:(W)")
    $script:IzinKapali = $true
    try {
        Add-Satir '10' 'F4: yeni yere yazma izni kapatıldı (icacls)' 0 $r.Kod
        $log = Join-Path $RaporDir 'al-kaldir-4.log'
        $metin = Invoke-Kaldirici $log @('/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART') 10
        Add-Satir '10' 'F4 kaldırıcı: günlükte "Kaldırma durdu"' 'var' $(if ($metin -match 'rma durdu: kurulum') { 'var' } else { 'yok' })
        Add-Satir '10' 'F4 kaldırıcı: sahte kayıt eski yerde' 'True' (Test-Path -LiteralPath $sahte)
        Add-Satir '10' 'F4 kaldırıcı: bin\al.py yerinde' 'True' (Test-Path -LiteralPath $al)
        $c = Invoke-KaldirCmd 'kaldir-cmd-10'
        Add-Satir '10' 'F4 KALDIR.cmd çıkış kodu' 3 $c.Kod
        Add-Satir '10' 'F4 KALDIR.cmd: konsolda "durduruldu"' 'var' $(if ($c.Cikti -match 'durduruldu') { 'var' } else { 'yok' })
        # kur 3 döndüyse kendi F4 metnini yazar; .cmd'nin F6 metni çıktıysa kur başka bir nedenle düşmüştür
        Add-Satir '10' 'F4 KALDIR.cmd: durduran (kur F4 metni mi, .cmd F6 metni mi)' 'kur (F4)' $(if ($c.Cikti -match 'kurulum klasoru silinmedi') { '.cmd (F6)' } else { 'kur (F4)' })
        Add-Satir '10' 'F4 KALDIR.cmd: sahte kayıt eski yerde' 'True' (Test-Path -LiteralPath $sahte)
        Add-Satir '10' 'F4 KALDIR.cmd: bin\al.py yerinde' 'True' (Test-Path -LiteralPath $al)
    } finally {
        $g = Invoke-Yerel 'icacls' @($Yeni, '/remove:d', $kullanici)
        $ret = @((Get-Acl -LiteralPath $Yeni).Access | Where-Object { $_.AccessControlType -eq 'Deny' }).Count
        if ($ret -eq 0) { $script:IzinKapali = $false }
        Add-Satir '10' 'F4: yazma izni geri açıldı (yasak kuralı)' 0 $ret
    }
    $t = Invoke-Yerel (Join-Path $Kok 'runtime\python.exe') @('-B', $al, 'kur', '--gecmisi-tasi')
    Add-Satir '10' 'F4: izin açılınca kur --gecmisi-tasi' 0 $t.Kod
    Add-Satir '10' 'F4: sahte kayıt yeni yere taşındı' 'True' (Test-Path -LiteralPath (Join-Path $Yeni "$kimlik.json"))
    Add-Satir '10' 'F4: eski yerde kayıt kalmadı' 0 (Get-Kayitlar $Eski).Count
}

function Invoke-Adim11 {
    Close-Uygulamalar
    $kimlik = New-SahteEskiKayit 'abcde1' 'F6'
    $sahte = Join-Path $Eski "$kimlik.json"
    $py = Join-Path $Kok 'runtime\python.exe'
    $al = Join-Path $Kok 'bin\al.py'
    $metinF6 = 'Kaldirma durduruldu; kurulum klasoru silinmedi.'
    Rename-Item -LiteralPath $py -NewName 'python.exe.yedek'
    try {
        $c = Invoke-KaldirCmd 'kaldir-cmd-11a'
        Add-Satir '11' 'F6 (a) python.exe yok: KALDIR.cmd çıkış kodu' 3 $c.Kod
        Add-Satir '11' "F6 (a) konsolda '$metinF6'" 'var' $(if ($c.Cikti.Contains($metinF6)) { 'var' } else { 'yok' })
        Add-Satir '11' 'F6 (a) sahte kayıt eski yerde' 'True' (Test-Path -LiteralPath $sahte)
        Add-Satir '11' 'F6 (a) bin\al.py yerinde' 'True' (Test-Path -LiteralPath $al)
    } finally {
        if (Test-Path -LiteralPath "$py.yedek") { Rename-Item -LiteralPath "$py.yedek" -NewName 'python.exe' }
    }
    Rename-Item -LiteralPath $al -NewName 'al.py.yedek'
    try {
        $c = Invoke-KaldirCmd 'kaldir-cmd-11b'
        Add-Satir '11' 'F6 (b) al.py yok: KALDIR.cmd çıkış kodu' 3 $c.Kod
        Add-Satir '11' "F6 (b) konsolda '$metinF6'" 'var' $(if ($c.Cikti.Contains($metinF6)) { 'var' } else { 'yok' })
        Add-Satir '11' 'F6 (b) sahte kayıt eski yerde' 'True' (Test-Path -LiteralPath $sahte)
        Add-Satir '11' 'F6 (b) kurulum klasörü yerinde (bin\al.py.yedek)' 'True' (Test-Path -LiteralPath "$al.yedek")
    } finally {
        if (Test-Path -LiteralPath "$al.yedek") { Rename-Item -LiteralPath "$al.yedek" -NewName 'al.py' }
    }
    $c = Invoke-KaldirCmd 'kaldir-cmd-11c'
    Add-Satir '11' 'F6 (c) geri konunca KALDIR.cmd çıkış kodu' 0 $c.Kod
    Add-Satir '11' 'F6 (c) kurulum klasörü duruyor mu' 'False' (Test-KokDuruyor 60 '11')
    Add-Satir '11' 'F6 (c) sahte kayıt yeni yere taşındı' 'True' (Test-Path -LiteralPath (Join-Path $Yeni "$kimlik.json"))
}

function Invoke-Adim12 {
    if ((Get-KuruluTur) -ne 'aday') { Install-Aday $script:AdayExe 'kur-6-son.log' '12' }
    Close-Uygulamalar
    Restore-Gercek
    $j = Invoke-Yardimci @('liste', '--kok', $Kok)
    $ids = @($j.liste | ForEach-Object { $_.id })
    Add-Satir '12' 'son durumda Geçmiş listesinde gerçek kayıtlar' $script:Gercek.Count @($script:Gercek | Where-Object { $ids -contains $_ }).Count
    Add-Satir '12' 'son kurulum aday (T078 kodu, geçmiş yeni yerden okunur)' 'aday' (Get-KuruluTur)
}

# ---------------------------------------------------------------- akış
$git = Invoke-Yerel 'git' @('-C', $Wt, 'rev-parse', '--short', 'HEAD')
[void]$script:Ust.Add("Başlangıç: $($Baslangic.ToString('yyyy-MM-dd HH:mm:ss')), bilgisayar $env:COMPUTERNAME, betik $BetikYolu (commit $($git.Cikti -join ''))")
[void]$script:Ust.Add("Kurulum kökü: $Kok; eski yer: $Eski; yeni yer: $Yeni; başlangıç adımı $BaslangicAdimi")
if ($OncekiKosu) { [void]$script:Ust.Add("Önceki koşunun dosyaları: $OncekiKosu") }
$script:PanoOzeti = (Get-PanoGoruntusu).Ozet
Write-Gunluk '=== T078 Windows denemesi başladı ==='
Write-RaporMd

$adimlar = @(
    @{ No = '0'; Ad = 'gerçek geçmişin yedeği'; Is = { Invoke-Adim0 } },
    @{ No = '1'; Ad = 'derleme'; Is = { Invoke-Adim1 } },
    @{ No = '2'; Ad = '3.6.0dan geçiş'; Is = { Invoke-Adim2 } },
    @{ No = '3'; Ad = 'masaya kayıt, Geçmiş görüntüleri, MSIX'; Is = { Invoke-Adim3 } },
    @{ No = '4'; Ad = 'etkileşimli kaldırma, Hayır'; Is = { Invoke-Adim4 } },
    @{ No = '5'; Ad = 'yeniden kurulum, Geçmiş'; Is = { Invoke-Adim5 } },
    @{ No = '6'; Ad = 'sessiz kaldırma'; Is = { Invoke-Adim6 } },
    @{ No = '7'; Ad = 'Evet yolu'; Is = { Invoke-Adim7 } },
    @{ No = '8'; Ad = 'KALDIR.cmd'; Is = { Invoke-Adim8 } },
    @{ No = '10'; Ad = 'F4 icacls kapısı'; Is = { Invoke-Adim10 } },
    @{ No = '11'; Ad = 'F6 runtime python kapısı'; Is = { Invoke-Adim11 } },
    @{ No = '12'; Ad = 'son kurulum ve gerçek geçmişin geri konması'; Is = { Invoke-Adim12 } }
)
if ($BaslangicAdimi -eq 4) {
    $adimlar = @($adimlar[0]) + @(@{ No = '1-3'; Ad = 'başlangıç adımı 4 (aday kurulu, önceki koşu)'; Is = { Invoke-Atlama } }) +
               @($adimlar | Where-Object { $_.No -notin @('0', '1', '2', '3') })
}
try {
    foreach ($a in $adimlar) {
        Write-Gunluk "--- Adım $($a.No): $($a.Ad)"
        try {
            & $a.Is
        } catch {
            Add-Satir $a.No "adım yarıda kaldı: $($a.Ad)" 'hatasız' ($_.Exception.Message) 'HATA'
            Add-Not "Koşu adım $($a.No)'de durdu; kalan adımlar koşmadı. Temizlik ve geri koyma aşağıda."
            break
        }
    }
} finally {
    Write-Gunluk '--- Temizlik'
    try {
        if ($script:IzinKapali -and (Test-Path -LiteralPath $Yeni)) {
            [void](Invoke-Yerel 'icacls' @($Yeni, '/remove:d', "$env:USERDOMAIN\$env:USERNAME"))
            Add-Not 'Temizlik: yeni yerin yazma yasağı kaldırıldı'
        }
        foreach ($y in @((Join-Path $Kok 'runtime\python.exe'), (Join-Path $Kok 'bin\al.py'))) {
            if (-not (Test-Path -LiteralPath $y) -and (Test-Path -LiteralPath "$y.yedek")) {
                Rename-Item -LiteralPath "$y.yedek" -NewName (Split-Path -Leaf $y)
                Add-Not "Temizlik: $y geri adlandırıldı"
            }
        }
        if ($script:DegisiklikBasladi -and -not $script:GeriKondu) {
            if ((Get-KuruluTur) -ne 'aday' -and $script:AdayExe -and (Test-Path -LiteralPath $script:AdayExe)) {
                Install-Aday $script:AdayExe 'kur-7-temizlik.log' '12'
            }
            Close-Uygulamalar
            Restore-Gercek
        }
    } catch {
        Add-Satir '12' 'temizlik ya da geri koyma' 'hatasız' ($_.Exception.Message) 'HATA'
        Add-Not "Gerçek geçmişin yedeği yerinde: $Yedek (elle geri konabilir)"
    }
    $sure = [int]((Get-Date) - $Baslangic).TotalMinutes
    [void]$script:Ust.Add("Bitiş: $((Get-Date).ToString('yyyy-MM-dd HH:mm:ss')), süre $sure dk")
    Write-RaporMd
    try {
        $kanitDir = Join-Path $Kanit $Damga
        New-Item -ItemType Directory -Force -Path $kanitDir | Out-Null
        Get-ChildItem -LiteralPath $RaporDir -File | Where-Object { $_.Extension -in @('.md', '.txt', '.log', '.png') } |
            Copy-Item -Destination $kanitDir -Force
        Write-Gunluk "Kanıt kopyalandı (depoya girmez): $kanitDir"
    } catch { Write-Gunluk "Kanıt kopyalanamadı: $($_.Exception.Message)" }
    try { Start-Uygulama $ClaudeUygulama } catch { Write-Gunluk "Claude Desktop açılamadı: $($_.Exception.Message)" }
    Remove-Item -LiteralPath $Kilit -Force -ErrorAction SilentlyContinue
    Write-Gunluk "=== Bitti. Rapor: $RaporMd ==="
}
