# CVE 脆弱性スキャン & SBOM ガイド (`security/`)

Trivy を使ってコンテナイメージや設定ファイルの既知の脆弱性（CVE）を検査し、ソフトウェア部品表（SBOM: CycloneDX 形式）を生成するためのディレクトリです。

## 実行方法

### Windows (PowerShell)
```powershell
# デフォルト (nginx:1.27-alpine) をスキャン
.\security\run_cve_scan.ps1

# 別のイメージを指定してスキャン（例: 旧バージョンでCVE検出を体験）
.\security\run_cve_scan.ps1 -TargetImage "nginx:1.20-alpine"
```

### macOS / Linux / WSL
```bash
bash security/run_cve_scan.sh nginx:1.27-alpine
bash security/run_cve_scan.sh nginx:1.20-alpine
```

## 結果の読み方（初心者向け）

| 項目 | 意味 |
|---|---|
| **Vulnerability (CVE ID)** | 世界共通の脆弱性番号（例: `CVE-2024-xxxx`）。検索すると詳細・影響・修正版が分かります。 |
| **Severity (深刻度)** | `CRITICAL`（最優先）> `HIGH` > `MEDIUM` > `LOW`。実務ではまず `CRITICAL` / `HIGH` かつ修正版ありのものを優先対応します。 |
| **Installed Version / Fixed Version** | 現在入っているバージョンと、脆弱性が修正されたバージョン。ベースイメージ更新で解消できることが多いです。 |
| **SBOM (`*-sbom.json`)** | コンテナの中に入っている全パッケージの一覧表。新しい重大 CVE が発表されたときに「自システムが影響を受けるか」を即座に調べるために使います。 |
