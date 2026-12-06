# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。plan は、problem.md の STEP 3 の手順 5 のコマンド（`terraform show -no-color day7.tfplan | sed ...`）の結果から貼ります。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 3 の plan の最後の行：Plan: 36 to add, 0 to change, 0 to destroy.
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```text
  # aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "i2+E1BjWjPbR/epVBL9zyipYNUwFNI/aiULW4oGIrTw="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```

- STEP 4 の apply の最後の行：Apply complete! Resources: 36 added, 0 changed, 0 destroyed.
- STEP 4 の `cloudfront_distribution_id`："EX8WN3TM8LHEE"
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：HTTP/2 401
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：

```text
2026-12-05T15:53:18.457000+00:00 2026/12/05/[$LATEST]f80d0ba54bfe409ab4fecb483345a32c Using model: us.amazon.nova-lite-v1:0
2026-12-05T15:53:20.230000+00:00 2026/12/05/[$LATEST]f80d0ba54bfe409ab4fecb483345a32c Bedrock response: {"output": {"message": {"content": [{"text": "こんばんは！いろいろな話題がありますね。最近のニュース、映画や本の感想、趣味の話題、旅行先での体験など、何でも構いません。あなたが興味がある話題があればぜひ教えてください！それとも、特定のテーマについて話し合ってみたいですか？例えば、\n\n1.  **テクノロジーと未来**: 人工知能やバーチャルリアリティの進化、宇宙探査の最新ニュースなど。\n2.  **文化とアート**: 最近の展示会やコンサート、新しいアーティストや本など。\n3.  **健康とウェルネス**: 最近の健康トレンド、ダイエットやフィットネスのヒントなど。\n4.  **環境とサステナビリティ**: 気候変動や環境保護の取り組み、エコフレンドリーなライフスタイルなど。\n\n具体的に興味がある話題があれば教えてください！"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 14, "outputTokens": 216, "totalTokens": 230, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-05T15:53:20.235000+00:00 2026/12/05/[$LATEST]f80d0ba54bfe409ab4fecb483345a32c REPORT RequestId: fa022036-cc01-45f8-8c14-9f0b5344ceca    Duration: 3312.97 ms    Billed Duration: 3565 ms        Memory Size: 128 MB     Max Memory Used: 90 MB  Init Duration: 251.92 ms
```

- 気づき・疑問：
ログインなしで curl を叩くと 401 で弾かれ、API Gateway側で認証チェックされていることが確認できた。
SSOのリージョンをap-northeast-1にしたが、ほかのリソースはすべてus-east-1にしたのはなぜか。

## 宿題

<!-- 基礎・実装・発展1・発展2の順に進め、できたところまで書いて提出します。 -->

- どこまで進んだか：発展1
- やったこと：
  - STEP 1〜5 を通して、Terraform でチャットアプリを AWS（us-east-1）に初回デプロイし、公開 URL でのログイン・チャット応答・未認証 API へのアクセス拒否（401）・CloudWatch Logs の出力を確認した。
  - `terraform state list` で作成されたリソースとアプリ構成の対応を整理し、STEP 5 のログのトークン数をもとに月額推論コストを試算した。
- 基礎の記録（動作・公開範囲・構成・月額試算。実装・発展1・発展2 は下の欄に書きます）：
  - **動作（STEP 5 のログより）**
    - 時刻：`2026-12-05T15:53:18Z`（UTC）
    - 使用モデル：`us.amazon.nova-lite-v1:0`
    - トークン数：入力 `14` トークン / 出力 `216` トークン（合計 `230` トークン）
    - 実行時間・メモリ：`Duration: 3312.97 ms`、`Billed Duration: 3565 ms`、`Init Duration: 251.92 ms`（コールドスタート）、`Max Memory Used: 90 MB` / `128 MB`
  - **公開範囲**
    - 画面の URL（CloudFront）はインターネットからアクセスでき、ログイン画面が表示される。
    - 画面からの新規サインアップ（Create Account）は無効化されており、`terraform.tfvars` の `allowed_emails` に登録したユーザー以外はログインできない。
    - API（API Gateway）は Cognito の認証トークンが必須であり、未ログイン状態で呼び出すと `HTTP/2 401` が返り、Lambda は実行されない。
  - **構成（`terraform state list` と役割の対応）**
    - 画面の配信（CDN / CloudFront）：`aws_cloudfront_distribution.website`、`aws_cloudfront_origin_access_control.website`
    - 画面ファイルの保存（S3）：`aws_s3_bucket.website`、`aws_s3_bucket_cors_configuration.website`、`aws_s3_bucket_policy.website`、`aws_s3_bucket_public_access_block.website`、`aws_s3_object.config_js`、`aws_s3_object.frontend["assets/index-CcxwEGk7.css"]`、`aws_s3_object.frontend["assets/index-Y9S7VBKr.js"]`、`aws_s3_object.index_html`
    - 利用者の認証（Cognito）：`aws_cognito_user_pool.chatbot`、`aws_cognito_user_pool_client.chatbot`、`aws_cognito_user.allowed[0]`
    - API の入口（API Gateway）：`aws_api_gateway_rest_api.chatbot`、`aws_api_gateway_resource.chat`、`aws_api_gateway_method.chat_post`、`aws_api_gateway_method.options["chat"]`、`aws_api_gateway_method.options["root"]`、`aws_api_gateway_integration.chat_post`、`aws_api_gateway_integration.options["chat"]`、`aws_api_gateway_integration.options["root"]`、`aws_api_gateway_method_response.options["chat"]`、`aws_api_gateway_method_response.options["root"]`、`aws_api_gateway_integration_response.options["chat"]`、`aws_api_gateway_integration_response.options["root"]`、`aws_api_gateway_authorizer.cognito`、`aws_api_gateway_deployment.chatbot`、`aws_api_gateway_stage.prod`、`aws_api_gateway_gateway_response.cors["DEFAULT_4XX"]`、`aws_api_gateway_gateway_response.cors["DEFAULT_5XX"]`
    - アプリの処理（Lambda）：`aws_lambda_function.chat`、`aws_iam_role.chat_lambda`、`aws_iam_role_policy_attachment.chat_lambda_basic`、`aws_lambda_permission.api_gateway`
    - 回答の生成（Bedrock）：`aws_iam_role_policy.chat_lambda_bedrock`（および Lambda 環境変数 `MODEL_ID`）
    - ログ（CloudWatch Logs）：`aws_cloudwatch_log_group.chat_lambda`
  - **月額試算（推論コスト・無料利用枠を引く前）**
    - 前提：利用者 100人 × 1日 10回 × 20日 = 月 20,000 回。1回あたり入力 14 トークン・出力 216 トークン（STEP 5 のログより。実際は会話履歴が蓄積するため入力トークンはさらに増える）。
    - 単価（Amazon Nova Lite / `us-east-1`）：入力 `$0.06 / 100万トークン`、出力 `$0.24 / 100万トークン`
    - 計算：
      - 入力：20,000 × 14 = 280,000 トークン（0.28M）→ `0.28 × $0.06 = $0.0168`
      - 出力：20,000 × 216 = 4,320,000 トークン（4.32M）→ `4.32 × $0.24 = $1.0368`
      - 推論の月額合計：**約 $1.05 / 月**
    - 補足：上記とは別に Lambda・API Gateway・CloudFront・S3・CloudWatch Logs の利用料がかかる（無料利用枠の条件は別途確認が必要）。
    - 参考ページ：https://aws.amazon.com/jp/nova/pricing/
- AI ツールを使った箇所と、自分で確かめた範囲：
  - AI ツールを使った箇所：環境構築時のエラー対処（Windows 環境での改行コード CRLF→LF 変換など）、構成の整理、月額試算の計算式の作成。
  - 自分で確かめた範囲：AWS SSO ログイン、Terraform の plan/apply、公開 URL からのログインとチャット応答、`curl` による 401 確認、CloudWatch Logs の取得、`terraform state list` の実行結果、Bedrock の料金単価。
- 気づき・疑問：
  - SSO のログイン窓口（`ap-northeast-1`）とアプリのデプロイ先（`us-east-1`）でリージョンが異なる理由が、Bedrock のモデル対応や運営側の認証基盤の配置によるものだと理解できた。
  - `terraform state list` を見ると、裏側で CORS 設定や IAM ロールなど細かいリソースまで含めて 36 個ものリソースが管理されていることが実感できた。

### 実装 の記録

<!-- 実装まで進んだら書きます。 -->

- 変更したところと理由：
  - `simplechat/terraform/terraform.tfvars` の `model_id` を `"us.amazon.nova-lite-v1:0"` から `"us.amazon.nova-micro-v1:0"` に変更した。
  - 理由：Amazon Nova Micro はテキスト特化の軽量・低コストモデル（入力 $0.035 / 出力 $0.14 per 1M tokens）であり、応答速度や回答の簡潔さにどのような変化が出るかを確認するため。
- plan の差分（最後の行と、変わるリソース）：
  - 最後の行：`Plan: 0 to add, 1 to change, 0 to destroy.`
  - 変わるリソース：`aws_lambda_function.chat`（update in-place。環境変数 `MODEL_ID` のみ `"us.amazon.nova-lite-v1:0" -> "us.amazon.nova-micro-v1:0"` に更新。出力の `model_id` も同様に更新）
- 変更の前後の結果（同じ質問での違い）：
  - **変更前（`us.amazon.nova-lite-v1:0`）**
    - トークン数：入力 `247` / 出力 `216`（合計 `463`）
    - 実行時間：`Duration: 3486.21 ms`（`Init Duration: 366.44 ms`）
    - 回答の傾向：4つのトピック（テクノロジーと未来、文化とアート、健康とウェルネス、環境とサステナビリティ）を丁寧な説明付きで提案。
  - **変更後（`us.amazon.nova-micro-v1:0`）**
    - トークン数：入力 `481`（※会話履歴の蓄積により増加） / 出力 `185`（合計 `666`）
    - 実行時間：`Duration: 3294.23 ms`（`Init Duration: 338.80 ms`）
    - 回答の傾向：5つのトピック（最新の映画やドラマ、本のレビュー、旅行体験、テクノロジーのトレンド、趣味やスポーツ）を提案。1項目あたりの文章が少し簡潔になり、出力トークン数と実行時間がやや減少した。
- 戻し方と、戻した結果：
  - 戻し方：`simplechat/terraform/terraform.tfvars` の `model_id` を `"us.amazon.nova-lite-v1:0"` に書き直し、`terraform plan -out=day7.tfplan` で差分（`Plan: 0 to add, 1 to change, 0 to destroy.`）を確認してから `terraform apply day7.tfplan` を実行。
  - 戻した結果：`Apply complete! Resources: 0 added, 1 changed, 0 destroyed.`（`terraform output model_id` が `"us.amazon.nova-lite-v1:0"` に戻り、再テスト後の Lambda ログでも `Using model: us.amazon.nova-lite-v1:0` となったことを確認）

### 発展1 の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：
  - 接続先：Gemini API（`https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent`）
  - 使用モデル：`gemini-3.5-flash-lite`
- API の仕様（認証・リクエストとレスポンスの形）：
  - 認証：HTTP ヘッダー `x-goog-api-key` に API キーを指定。
  - リクエスト：JSON の `contents` 配列に `role`（`user` / `model`。画面側の `assistant` を `model` に変換）と `parts: [{"text": ...}]` を指定。生成設定は `generationConfig`（`maxOutputTokens`、`temperature`、`topP`）。
  - レスポンス：回答本文は `candidates[0].content.parts[0].text`、トークン数は `usageMetadata` に格納される。
- API キーの渡し方：
  - Terraform の state に平文で残らないよう、AWS CLI（`aws secretsmanager create-secret`）で AWS Secrets Manager（`simplechat/gemini-api-key`）に直接保存した。
  - Terraform では `data "aws_secretsmanager_secret"` で ARN のみを参照し、Lambda 実行ロールにそのシークレット限定の `secretsmanager:GetSecretValue` 権限を付与。Lambda 環境変数 `GEMINI_API_KEY_SECRET_ARN` 経由で ARN を渡し、Python コード内のグローバル変数にキャッシュして再利用した。
- 観測した失敗と、その原因・修正の根拠：
  - `aws secretsmanager create-secret` 実行時に `Token has expired and refresh failed` エラーが発生。AWS SSO のトークン期限切れが原因だったため、`aws sso login --use-device-code --profile lecture-practical-ai-engineering` で再ログインしてから実行し解消した。
- 動作の結果（Lambda のログなど）：
  - `plan`：`Plan: 1 to add, 1 to change, 0 to destroy.`（`aws_iam_role_policy.chat_lambda_secrets` 追加、`aws_lambda_function.chat` 更新）
  - ログ：`Using model: gemini-3.5-flash-lite`、`finishReason: STOP`、`usageMetadata`（`promptTokenCount: 2162`、`candidatesTokenCount: 122`、`totalTokenCount: 2284`）、`Duration: 3789.01 ms`、`Max Memory Used: 91 MB`、`Init Duration: 390.32 ms`
- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：
  - `plan` の最後の行：`Plan: 0 to add, 1 to change, 1 to destroy.`
  - ログの `Using model:`：`Using model: us.amazon.nova-lite-v1:0`

### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

- 2-1 判断の基準（Green を出す前に決めたもの）：
- 2-1 Green の変更：
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：
- 2-1 切り替えたか、切り戻したか、その理由：
- 2-1 切り戻しにかかった時間：
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：
- 2-2 使った AI と、指示（貼り付け）：
- 2-2 ① デプロイの報告と、自分の判断：
- 2-2 ② カナリアの状況の報告と、自分の判断：
- 2-2 ③ 切り替えの報告と、自分の判断：
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：済
- `terraform destroy` の最後の行：Destroy complete! Resources: 36 destroyed.
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：バケット simplechat-tfstate-XXXXXXXXXXXX-us-east-1 を削除しました。
