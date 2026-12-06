import json
import os
import re
import urllib.request
import urllib.error
import boto3


def extract_region_from_arn(arn):
    match = re.search('arn:aws:lambda:([^:]+):', arn)
    if match:
        return match.group(1)
    return "us-east-1"


# グローバル変数（コールドスタート時に一度だけ取得して再利用）
gemini_api_key = None

MODEL_ID = os.environ.get("MODEL_ID", "gemini-3.5-flash-lite")
GEMINI_API_KEY_SECRET_ARN = os.environ.get("GEMINI_API_KEY_SECRET_ARN", "")

MAX_MESSAGE_CHARS = 4000
MAX_HISTORY_MESSAGES = 20

RESPONSE_HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token",
    "Access-Control-Allow-Methods": "OPTIONS,POST"
}


class BadRequest(Exception):
    pass


def make_response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": RESPONSE_HEADERS,
        "body": json.dumps(body)
    }


def get_gemini_api_key(region):
    global gemini_api_key
    if gemini_api_key is None:
        if not GEMINI_API_KEY_SECRET_ARN:
            raise RuntimeError("GEMINI_API_KEY_SECRET_ARN is not set")
        sm_client = boto3.client("secretsmanager", region_name=region)
        secret = sm_client.get_secret_value(SecretId=GEMINI_API_KEY_SECRET_ARN)
        gemini_api_key = secret["SecretString"].strip()
    return gemini_api_key


def invoke_gemini(model_id, payload, api_key):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_id}:generateContent"
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Gemini API HTTP {e.code}: {err_body}")


def parse_request(event):
    try:
        body = json.loads(event.get('body') or '')
    except json.JSONDecodeError:
        raise BadRequest("request body must be JSON")
    if not isinstance(body, dict):
        raise BadRequest("request body must be a JSON object")

    message = body.get('message')
    if not isinstance(message, str) or not message.strip():
        raise BadRequest("message must be a non-empty string")
    if len(message) > MAX_MESSAGE_CHARS:
        raise BadRequest(f"message must be at most {MAX_MESSAGE_CHARS} characters")

    conversation_history = body.get('conversationHistory', [])
    if not isinstance(conversation_history, list):
        raise BadRequest("conversationHistory must be a list")
    for msg in conversation_history:
        if (not isinstance(msg, dict)
                or msg.get("role") not in ("user", "assistant")
                or not isinstance(msg.get("content"), str)
                or len(msg["content"]) > MAX_MESSAGE_CHARS):
            raise BadRequest("conversationHistory has an invalid message")

    history = conversation_history[-MAX_HISTORY_MESSAGES:]
    while history and history[0]["role"] != "user":
        history = history[1:]

    return message, history


def lambda_handler(event, context):
    try:
        region = extract_region_from_arn(context.invoked_function_arn)
        api_key = get_gemini_api_key(region)

        message, conversation_history = parse_request(event)

        print("Processing message:", message)
        print("Using model:", MODEL_ID)

        # 画面とのやり取り用（assistant のまま維持）
        messages = conversation_history.copy()
        messages.append({
            "role": "user",
            "content": message
        })

        # Gemini API 用に変換（assistant -> model, content -> parts）
        gemini_contents = []
        for msg in messages:
            role = "model" if msg["role"] == "assistant" else "user"
            gemini_contents.append({
                "role": role,
                "parts": [{"text": msg["content"]}]
            })

        request_payload = {
            "contents": gemini_contents,
            "generationConfig": {
                "maxOutputTokens": 512,
                "temperature": 0.7,
                "topP": 0.9
            }
        }

        print("Calling Gemini API with payload:", json.dumps(request_payload, ensure_ascii=False))

        response_body = invoke_gemini(MODEL_ID, request_payload, api_key)
        print("Gemini response:", json.dumps(response_body, default=str, ensure_ascii=False))

        candidates = response_body.get("candidates") or []
        parts = candidates[0].get("content", {}).get("parts", []) if candidates else []
        if not parts or "text" not in parts[0]:
            raise Exception("No response content from the model")

        assistant_response = parts[0]["text"]

        messages.append({
            "role": "assistant",
            "content": assistant_response
        })

        return make_response(200, {
            "success": True,
            "response": assistant_response,
            "conversationHistory": messages
        })

    except BadRequest as error:
        print("Bad request:", str(error))
        return make_response(400, {
            "success": False,
            "error": str(error)
        })

    except Exception as error:
        print("Error:", str(error))
        return make_response(500, {
            "success": False,
            "error": "Internal server error"
        })