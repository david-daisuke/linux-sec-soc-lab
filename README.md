# 🛡️ Linux Security & Mini-SOC Lab (`linux-sec-soc-lab`)

**「Webサーバーの防御」×「攻撃の検知・可視化（ミニSOC）」×「CI/CD自動検証」** を、自分のPCの中だけ（安全なDocker環境）でまるごと動かして学べる・見せられる実践ポートフォリオです。

> **初心者の方へ**：難しいサーバー構築はすべて自動化してあります。コマンドを数行コピペするだけで、下の画面のような本格的なセキュリティ監視ラボが自分のPCで立ち上がります！

---

## 📸 実際の動作画面

### 1. Grafana — ミニ SOC 監視ダッシュボード
模擬攻撃を流し込むと、正常アクセス・遮断件数（`403` / `429`）・攻撃タグ検知数・リクエストレートがリアルタイムに可視化されます。

![Grafana SOC ダッシュボード](docs/images/grafana-soc-dashboard.png)

### 2. Prometheus — メトリクス検索
Webサーバーが受け取ったリクエスト総数（`nginx_http_requests_total`）や接続数などを、いつでも検索・グラフ化できます。

![Prometheus メトリクス検索](docs/images/prometheus-metrics.png)

### 3. Prometheus — アラートルール
サーバー停止（`TargetWebDown`）や短時間のアクセス急増（`HighRequestBurstDetected`）を自動監視するルールが組み込まれています。

![Prometheus アラートルール](docs/images/prometheus-alerts.png)

---

## 💡 このプロジェクトで何が学べる・アピールできる？

| 分野 | 実装していること |
|---|---|
| **防御（Hardening）** | Nginx によるレート制限（`429`）・SQLi/XSS/パストラバーサル/機密ファイル探索の遮断（`403`）・セキュリティヘッダー付与・バージョン隠蔽 |
| **監視・検知（Mini-SOC）** | 構造化 JSON ログの自動収集（Promtail → Loki）、メトリクス監視＆アラート（Prometheus）、ダッシュボード自動生成（Grafana） |
| **実 Linux 対策キット** | Ubuntu/Debian サーバー向けの堅牢化スクリプト（SSH鍵認証強制 / UFW / fail2ban / auditd）と読み取り専用チェックスクリプト |
| **CI/CD 自動検証** | GitHub Actions で Docker Compose / JSON / YAML / Python / Nginx 設定 / ShellCheck を自動チェック |

---

## 🏗️ システム構成図

```mermaid
flowchart LR
    SIM["simulator<br/>(模擬アクセス / 攻撃テスト)"] -->|正常・異常リクエスト| WEB["target-web<br/>(Nginx 防御層)"]
    WEB -->|JSON アクセスログ| PT["Promtail<br/>(ログ回収係)"]
    WEB -->|/stub_status| EXP["nginx-exporter<br/>(数値変換係)"]
    PT -->|ログ送信| LOKI["Loki<br/>(ログ倉庫)"]
    EXP -->|数値データ| PROM["Prometheus<br/>(メトリクス監視・アラート)"]
    LOKI --> GRAF["Grafana<br/>(SOC ダッシュボード)"]
    PROM --> GRAF
```

### 登場するツールを「ひとことで言うと？」
| ツール名 | 役割（やさしい説明） |
|---|---|
| **Nginx (`target-web`)** | 守りたい対象の Web サーバー。怪しいアクセスをブロックし、記録を残します。 |
| **Promtail** | Nginx のログファイルをリアルタイムに監視して、Loki に届ける「回収係」です。 |
| **Loki** | 大量のログをまとめて保存・検索できるようにする「ログの倉庫」です。 |
| **nginx-exporter** | Nginx の稼働状況やリクエスト数を Prometheus が読める形式に変換する「通訳」です。 |
| **Prometheus** | サーバーの数値を定期記録し、異常があればアラートを出す「監視員」です。 |
| **Grafana** | Loki と Prometheus のデータをきれいなグラフで表示する「監視モニター」です。 |
| **simulator** | 正常アクセスや安全なダミー攻撃（SQLi風・探索・連打）を送って防御を試すスクリプトです。 |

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

> すべてのポートは安全のため `127.0.0.1`（自分のPCの中だけ）に公開されます。

### Step 3. 画面を開く

| サービス | URL | ログイン情報 |
|---|---|---|
| **Grafana**（SOCダッシュボード） | http://127.0.0.1:13000 | ID: `admin` / PW: `changeme_local_only`（`.env` で変更可能） |
| **Prometheus**（メトリクス/アラート） | http://127.0.0.1:9090 | 不要 |
| **保護対象 Web サーバー** | http://127.0.0.1:8080 | 不要 |

> **なぜ Grafana が `13000` 番ポートなの？**  
> Windows の Hyper-V / WSL2 環境ではポート `3000` 周辺がシステムに予約されて衝突することが多いため、確実に起動しやすい `13000` 番をデフォルトにしています。

### Step 4. 模擬トラフィック＆攻撃テストを流し込む

まずは 1 回だけテストして、全項目が正しく防御されるか確認します：
```bash
docker compose --profile test run --rm simulator
```

グラフにしっかり波を作りたい場合は、複数ラウンド（例：12ラウンド）実行します：
```bash
docker compose --profile test run --rm simulator python simulate_traffic.py --target http://target-web:8080 --rounds 12 --burst-count 20 --round-delay 1.5
```

**結果の見かた：**
- 正常アクセス（`/`, `/api/status`, `/login`） → `HTTP 200`（許可）
- SQLi / XSS / パストラバーサル / `.env`・`.git`・`/wp-admin` 探索 → `HTTP 403` または `400`（遮断）
- `/login` への短時間連打（バーストアクセス） → `HTTP 429`（レート制限発動）

Grafana で **`Dashboards` → `SOC Lab` → `Linux Security & Mini-SOC Overview`** を開くと、遮断された件数やログをリアルタイムに確認できます。

### Step 5. Prometheus でよく使うクエリ（コピペでOK）
http://127.0.0.1:9090/query の入力欄に貼って **Execute → Graph** タブを押してみてください。

| 見たいもの | 貼り付けるクエリ (PromQL) |
|---|---|
| 累積リクエスト総数 | `nginx_http_requests_total` |
| 1分間のリクエストレート（req/s） | `rate(nginx_http_requests_total[1m])` |
| 現在のアクティブ接続数 | `nginx_connections_active` |
| Webサーバー稼働状態（1=UP） | `nginx_up` |

### Step 6. 終わったら後片付け
```bash
docker compose down -v
```
（※ `-v` を付けると保存したログ・メトリクスもきれいに削除されます）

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

---

## 🐧 実 Linux サーバー向け堅牢化キット (`linux-hardening/`)

Windows 上の Docker Desktop ではホストカーネル依存の `fail2ban` / `ufw` を直接動かすことが難しいため、実 Linux（Ubuntu / Debian 系）向けのベースラインスクリプトを同梱しています。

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
- `docker compose config --quiet`（Compose 定義の検証）
- `python3 -m py_compile simulator/simulate_traffic.py`（Python 構文チェック）
- JSON / YAML ファイルの構文チェック
- `shellcheck`（シェルスクリプトの静的解析）
- `nginx -t`（Nginx コンテナ内での設定テスト）

---

## 📁 ファイル構成

```text
linux-sec-soc-lab/
├── docker-compose.yml              # ワンコマンド起動定義
├── .env.example                    # 環境変数サンプル
├── docs/images/                    # README 用の動作確認スクリーンショット
├── nginx/                          # 防御設定・検証用HTML/JSON
├── monitoring/                     # Loki / Promtail / Prometheus / Grafana
├── simulator/simulate_traffic.py   # 模擬トラフィック・防御検証スクリプト
├── linux-hardening/                # 実 Linux 向け harden.sh / verify.sh
└── .github/workflows/ci.yml        # GitHub Actions 自動検証
```

---

## 🔒 安全上の注意
- `simulator/simulate_traffic.py` には **`localhost` / `127.0.0.1` / `target-web` 以外には送信しないセーフガード** を組み込んでいます。
- 必ずご自身の管理下にあるローカル検証環境でのみ実行してください。
