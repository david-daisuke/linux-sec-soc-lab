# 🛡️ Linux Security & Mini-SOC Lab (`linux-sec-soc-lab`)

**「Webサーバーの防御」×「攻撃の検知・可視化（ミニSOC）」×「CVE 学習・スキャン」×「フォレンジック証拠保全」×「CI/CD 自動検証」** を、自分の PC の中だけ（安全な Docker 環境）でまるごと動かして学べる・見せられる実践ポートフォリオです。

> **初心者の方へ**：難しいサーバー構築はすべて自動化してあります。コマンドを数行コピペするだけで、下の画面のような本格的なセキュリティ監視ラボが自分の PC で立ち上がります！

---

## 📸 実際の動作画面

### 1. Grafana — ミニ SOC 監視ダッシュボード
模擬攻撃を流し込むと、正常アクセス・遮断件数（`403` / `429`）・攻撃タグ検知数・リクエストレート・HTTP ステータス比率／攻撃種別比率（円グラフ）がリアルタイムに可視化されます。

![Grafana SOC ダッシュボード](docs/images/grafana-soc-dashboard.png)

### 2. Grafana Explore (Loki) — 攻撃の痕跡ログ検索
`{job="nginx", attack_tag="path_traversal"}` でパストラバーサル試行の痕跡（**Total: 92 件**）をピンポイント抽出している画面です。

![Grafana Loki Explore 攻撃痕跡検索](docs/images/grafana-loki-explore.png)

### 3. Prometheus — メトリクス検索
Web サーバーが受け取ったリクエスト総数（`nginx_http_requests_total`）や接続数などを検索・グラフ化できます。

![Prometheus メトリクス検索](docs/images/prometheus-metrics.png)

### 4. Prometheus — アラートルール
サーバー停止（`TargetWebDown`）や短時間のアクセス急増（`HighRequestBurstDetected`）を自動監視するルールが組み込まれています。

![Prometheus アラートルール](docs/images/prometheus-alerts.png)

---

## 💡 このプロジェクトで何が学べる・アピールできる？

| 分野 | 実装していること |
|---|---|
| **防御（Hardening）** | Nginx によるレート制限（`429`）・SQLi/XSS/パストラバーサル/機密ファイル探索の遮断（`403`）・セキュリティヘッダー付与・バージョン隠蔽・限定スコープ CSP |
| **監視・検知（Mini-SOC）** | 構造化 JSON ログの自動収集（Promtail → Loki）、メトリクス監視＆アラート（Prometheus）、円グラフ含むダッシュボード自動生成（Grafana） |
| **CVE 学習・スキャン** | 初心者向け CVE 解説ビューア（`cve.html`・NVD API 連携）＋ Trivy による CVE スキャン & CycloneDX SBOM 自動生成 |
| **対策前 vs 対策後デモ** | 非 root・`read_only`・`cap_drop: ALL` で隔離された教育用アプリ `vuln-demo`（SQLi / XSS / パストラバーサル / 情報露出を比較） |
| **フォレンジック証拠保全** | `forensics-capture` により、ログから攻撃・遮断イベントだけを抽出してサマリー・JSONL・CSV タイムラインを保存 |
| **実 Linux 対策キット** | Ubuntu/Debian サーバー向けの堅牢化スクリプト（SSH 鍵認証強制 / UFW / fail2ban / auditd）と読み取り専用チェックスクリプト |
| **CI/CD 自動検証** | GitHub Actions で Compose / Python / JSON / YAML / ShellCheck / Nginx 設定 / Trivy セキュリティ検査を全自動実行 |

---

## 🏗️ システム構成図

```mermaid
flowchart LR
    SIM["simulator<br/>(模擬アクセス / 攻撃テスト)"] -->|正常・異常リクエスト| WEB["target-web<br/>(Nginx 防御層 + CVE解説ビューア)"]
    WEB -->|JSON アクセスログ| PT["Promtail<br/>(ログ回収係)"]
    WEB -->|/stub_status| EXP["nginx-exporter<br/>(数値変換係)"]
    PT -->|ログ送信| LOKI["Loki<br/>(ログ倉庫)"]
    EXP -->|数値データ| PROM["Prometheus<br/>(メトリクス監視・アラート)"]
    LOKI --> GRAF["Grafana<br/>(SOC ダッシュボード / Explore)"]
    PROM --> GRAF
    WEB -.->|read-only ログ| FOR["forensics-capture<br/>(証拠レポート出力)"]
```

### 登場するツールを「ひとことで言うと？」
| ツール名 | 役割（やさしい説明） |
|---|---|
| **Nginx (`target-web`)** | 守りたい対象の Web サーバー。怪しいアクセスをブロックし、記録を残します。初心者向け **CVE 解説ビューア** も内蔵しています。 |
| **Promtail** | Nginx のログファイルをリアルタイムに監視して、Loki に届ける「回収係」です。 |
| **Loki** | 大量のログをまとめて保存・検索できるようにする「ログの倉庫」です。 |
| **nginx-exporter** | Nginx の稼働状況やリクエスト数を Prometheus が読める形式に変換する「通訳」です。 |
| **Prometheus** | サーバーの数値を定期記録し、異常があればアラートを出す「監視員」です。 |
| **Grafana** | Loki と Prometheus のデータをグラフ表示したり、ログを詳しく検索したりする「監視モニター」です。 |
| **simulator** | 正常アクセスや安全なダミー攻撃（SQLi風・探索・連打）を送って防御を試すスクリプトです。 |
| **forensics-capture** | ログの中から攻撃・遮断イベントだけを抜き出して、レポートや CSV に保存する「証拠保全係」です。 |
| **Trivy (`security/`)** | コンテナや設定ファイルに既知の脆弱性（CVE）がないか調べるスキャナーです。 |

---

## 🚀 はじめかた（ステップバイステップ）

### 事前に必要なもの
- **Docker Desktop**（インストールして起動済みであること）
- （任意）Git / Python 3

### Step 1. リポジトリを取得する
```bash
git clone https://github.com/david-daisuke/linux-sec-soc-lab.git
cd linux-sec-soc-lab
```

### Step 2. 設定ファイル `.env` を作成して起動する

**Windows (PowerShell):**
```powershell
copy .env.example .env
docker compose up -d
```

**macOS / Linux:**
```bash
cp .env.example .env
docker compose up -d
```

> すべてのポートは安全のため `127.0.0.1`（自分の PC の中だけ）に公開されます。

### Step 3. 各画面を開く

| サービス | URL | ログイン情報 |
|---|---|---|
| **Grafana**（SOC ダッシュボード / Explore） | http://127.0.0.1:13000 | ID: `admin` / PW: `changeme_local_only`（`.env` で変更可能） |
| **Prometheus**（メトリクス / アラート） | http://127.0.0.1:9090 | 不要 |
| **保護対象 Web サーバー** | http://127.0.0.1:8080 | 不要 |
| **CVE 解説ビューア（初心者向け）** | http://127.0.0.1:8080/cve.html | 不要 |

> **なぜ Grafana が `13000` 番ポートなの？**  
> Windows の Hyper-V / WSL2 環境ではポート `3000` 周辺がシステムに予約されて衝突することが多いため、確実に起動しやすい `13000` 番をデフォルトにしています。

### Step 4. 模擬トラフィック＆攻撃テストを流し込む

まずは 1 回だけテストして、全項目が正しく防御されるか確認します：
```bash
docker compose --profile test run --rm simulator
```

グラフにしっかり波を作りたい場合は、複数ラウンド（例：20 ラウンド）実行します：
```bash
docker compose --profile test run --rm simulator python simulate_traffic.py --target http://target-web:8080 --rounds 20 --burst-count 25 --round-delay 2
```

**結果の見かた：**
- 正常アクセス（`/`, `/api/status`, `/login`） → `HTTP 200`（許可）
- SQLi / XSS / パストラバーサル / `.env`・`.git`・`/wp-admin` 探索 → `HTTP 403` または `400`（遮断）
- `/login` への短時間連打（バーストアクセス） → `HTTP 429`（レート制限発動）

### Step 5. Grafana Explore (Loki) で攻撃の痕跡を検索する
> ⚠️ `{job="nginx", ...}` のようなログ検索クエリは **Prometheus（`9090`）ではなく、Grafana → Explore → データソース `Loki`** に入れます。

1. http://127.0.0.1:13000/explore を開く
2. 左上のデータソースで **`Loki`** を選ぶ
3. **`> A (Loki)`** の左の **`>`** をクリックして展開する
4. 右側の **`Builder | Code`** から **`Code`** を選ぶ
5. 以下のクエリを貼り付け、右上の **青い更新ボタン**（または `Shift + Enter`）を押す

| 探したい痕跡 | Loki クエリ (LogQL) |
|---|---|
| パストラバーサル試行 | `{job="nginx", attack_tag="path_traversal"}` |
| SQL インジェクション試行 | `{job="nginx", attack_tag="sqli"}` |
| XSS 試行 | `{job="nginx", attack_tag="xss"}` |
| 機密ファイル探索 (`.env` 等) | `{job="nginx", attack_tag="recon_scan"}` |
| レート制限で遮断 (429) | `{job="nginx", status="429"}` |

### Step 6. 攻撃の痕跡をファイルに証拠保全する（フォレンジック）
```bash
docker compose --profile forensics run --rm forensics-capture
```

`reports/attack-evidence/` に以下の 3 ファイルが出力されます（`.gitignore` で除外済み）：
- `attack-summary.txt`（攻撃種別・攻撃元 IP・よく狙われた URL TOP10 のサマリー）
- `attack-events.jsonl`（攻撃・遮断イベントだけを抽出した生データ）
- `timeline.csv`（Excel / スプレッドシートでそのまま開けるタイムライン）

### Step 7. Prometheus でよく使うクエリ（メトリクス）
http://127.0.0.1:9090/query の入力欄に貼って **Execute → Graph** タブを押してみてください。

| 見たいもの | 貼り付けるクエリ (PromQL) |
|---|---|
| 累積リクエスト総数 | `nginx_http_requests_total` |
| 1分間のリクエストレート（req/s） | `rate(nginx_http_requests_total[1m])` |
| 現在のアクティブ接続数 | `nginx_connections_active` |
| Web サーバー稼働状態（1=UP） | `nginx_up` |

### Step 8. 終わったら後片付け
```bash
docker compose down -v
```
（※ `-v` を付けると保存したログ・メトリクスもきれいに削除されます）

---

## 🧪 CVE 学習・スキャン・対策比較ラボ

### 1. 初心者向け CVE 解説ビューア (`http://127.0.0.1:8080/cve.html`)
代表的な 6 つの CVE（`CVE-2021-41773`, `CVE-2021-44228`, `CVE-2014-6271`, `CVE-2017-5638`, `CVE-2023-44487`, `CVE-2024-6387`）を、**日常のたとえ話・被害イメージ・攻撃側のステップ・1行ずつコメント付きの安全な概念スクリプト・防御策・Loki 検索クエリ** 付きで学べます。
カタログ以外の CVE 番号も NVD 公開 API から検索できます。

### 2. Trivy で CVE スキャン & SBOM（ソフトウェア部品表）生成
**Windows (PowerShell):**
```powershell
.\security\run_cve_scan.ps1
# 旧バージョンで CVE 検出を体験したい場合:
.\security\run_cve_scan.ps1 -TargetImage "nginx:1.20-alpine"
```

**macOS / Linux / WSL:**
```bash
bash security/run_cve_scan.sh nginx:1.27-alpine
```

結果（`*-cve.json` / `*-sbom.json`）は `reports/` に保存されます。読み方は [security/README.md](security/README.md) を参照してください。

### 3. 脆弱なアプリ vs 堅牢化したアプリの比較デモ (`vuln-demo`)
**明示的に `--profile vuln-lab` を付けたときだけ**、非 root・`read_only`・`cap_drop: ALL`・`127.0.0.1:8081` 限定で起動する安全な教育用デモです。

```bash
docker compose --profile vuln-lab up -d --build vuln-demo
```

| 脆弱性パターン | 対策前（脆弱） | 対策後（安全） |
|---|---|---|
| SQL インジェクション | `http://127.0.0.1:8081/vuln/user?name=alice%27%20OR%20%271%27=%271`（全件取得） | `http://127.0.0.1:8081/safe/user?name=alice%27%20OR%20%271%27=%271`（0件） |
| 反射型 XSS | `http://127.0.0.1:8081/vuln/echo?msg=%3Cscript%3Ealert(1)%3C/script%3E` | `http://127.0.0.1:8081/safe/echo?msg=%3Cscript%3Ealert(1)%3C/script%3E`（エスケープ済み） |
| パストラバーサル | `http://127.0.0.1:8081/vuln/file?name=../secret_mock.txt`（ダミー秘密ファイル閲覧） | `http://127.0.0.1:8081/safe/file?name=../secret_mock.txt`（`403` 遮断） |
| デバッグ情報露出 | `http://127.0.0.1:8081/vuln/debug` | `http://127.0.0.1:8081/safe/debug`（`403` 遮断） |

---

## 🛠️ 構築中に実際に遭遇したトラブル＆解決記録

このラボを動かす中で実際に発生し、修正したポイントです：

1. **Windows で Grafana が `3000` 番ポートにバインドできない**
   - 原因：`netsh interface ipv4 show excludedportrange protocol=tcp` で確認したところ、Windows 側の除外ポート範囲（`2968-3067` / `3222-3321`）と衝突していた。
   - 解決：`.env` と `docker-compose.yml` のデフォルト公開ポートを `13000` に変更。
2. **Nginx のレート制限（`429`）が効かず `200` が返り続けた**
   - 原因：Nginx の `return 200` は `rewrite` フェーズで処理されるため、`preaccess` フェーズの `limit_req` より先にレスポンスが返っていた。
   - 解決：`/login` と `/api/status` を静的 JSON ファイル（`try_files`）で返す構成に変更し、確実に `429` が発動するように修正。
3. **Grafana の Loki パネルだけ `No data` になった**
   - 原因：Docker 公式の `nginx:1.27-alpine` は `/var/log/nginx/access.log` が `/dev/stdout` へのシンボリックリンクになっており、Promtail がファイルを直接 tail できなかった。
   - 解決：ログ出力先を通常ファイル（`soc-access.log` / `soc-error.log`）に変更し、Promtail からのログ取り込みを復旧。
4. **`{job="nginx", ...}` が Prometheus で `Empty query result` になった**
   - 原因：LogQL（Loki 用クエリ）を Prometheus（メトリクス専用）に貼り付けていた。
   - 解決：Grafana → Explore → `Loki` で `Code` モードに切り替えて実行するよう案内を明確化。
5. **GitHub Actions CI の `ShellCheck` / `Trivy` 失敗を解消**
   - `linux-hardening/harden.sh` の `eval` を削除し `SC2294` を解消。
   - `aquasecurity/trivy-action` の解決エラーを、`aquasec/trivy:0.58.1` コンテナ直接実行方式へ切り替えて全ジョブ成功（グリーン）化。

---

## 🐧 実 Linux サーバー向け堅牢化キット (`linux-hardening/`)

```bash
# 何を実行するか確認のみ（安全のためデフォルトは dry-run）
bash linux-hardening/harden.sh

# 現在の堅牢化状態をチェック（読み取り専用・変更なし）
bash linux-hardening/verify.sh
```

> 本番サーバーへ適用する場合は、SSH 鍵認証が設定済みであることを確認したうえで `sudo bash linux-hardening/harden.sh --apply` を実行してください。

---

## 🔄 CI/CD 自動検証（GitHub Actions）

PR / `main` ブランチへの push 時に、[.github/workflows/ci.yml](.github/workflows/ci.yml) が以下を自動チェックします：
- **基本検証 (`validate`)**：`docker compose config` / Python 構文（`simulator`, `vuln-demo`, `forensics`）/ JSON & YAML 構文 / `shellcheck` / `nginx -t`
- **セキュリティ自動検査 (`security-scan`)**：`aquasec/trivy:0.58.1` によるファイルシステム検査（`vuln`, `misconfig`, `secret`）および `vuln-demo` イメージの CVE スキャン

---

## 📁 ファイル構成

```text
linux-sec-soc-lab/
├── docker-compose.yml              # ワンコマンド起動定義 (test / vuln-lab / security / forensics)
├── .env.example                    # 環境変数サンプル
├── docs/images/                    # README 用の動作確認スクリーンショット（4枚）
├── nginx/                          # 防御設定・トップページ・初心者向け CVE 解説ビューア
├── monitoring/                     # Loki / Promtail / Prometheus / Grafana (円グラフ含む)
├── simulator/simulate_traffic.py   # 模擬トラフィック・防御検証スクリプト
├── forensics/collect_evidence.py   # 攻撃痕跡の抽出・証拠レポート生成スクリプト
├── vuln-demo/                      # 対策前 vs 対策後 比較用サンプルアプリ (read_only / 非root)
├── security/                       # Trivy CVE スキャン & SBOM 生成スクリプト
├── linux-hardening/                # 実 Linux 向け harden.sh / verify.sh
└── .github/workflows/ci.yml        # GitHub Actions 自動検証 + Trivy セキュリティスキャン
```

---

## 🔒 安全上の注意
- `simulator/simulate_traffic.py` には **`localhost` / `127.0.0.1` / `target-web` 以外には送信しないセーフガード** を組み込んでいます。
- `cve.html` のコード例は学習・防御確認用の安全な概念スクリプトであり、悪用可能な攻撃コードは含まれていません。
- 必ずご自身の管理下にあるローカル検証環境でのみ実行してください。
