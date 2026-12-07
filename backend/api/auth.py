import os
import re
from datetime import datetime, timezone

from bson import ObjectId
from flask import jsonify, request
from google.auth.transport.requests import Request as GoogleRequest
from google.oauth2 import id_token
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from . import api_bp


_mongo_client = None


def _google_client_id():
    return os.getenv("GOOGLE_CLIENT_ID", "").strip()


def _get_database():
    global _mongo_client
    mongo_uri = os.getenv("MONGODB_URI", "").strip()
    if not mongo_uri:
        raise RuntimeError("MONGODB_URI 尚未設定。")

    if _mongo_client is None:
        _mongo_client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
        _mongo_client.admin.command("ping")

    database_name = os.getenv("MONGODB_DATABASE", "learning_shiguang").strip()
    if not database_name:
        raise RuntimeError("MONGODB_DATABASE 尚未設定。")
    return _mongo_client[database_name]


def _serialize(value):
    if isinstance(value, ObjectId):
        return str(value)
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, list):
        return [_serialize(item) for item in value]
    if isinstance(value, dict):
        return {key: _serialize(item) for key, item in value.items()}
    return value


def _verify_google_token(token):
    client_id = _google_client_id()
    if not client_id:
        return None, (jsonify({"error": "後端尚未設定 GOOGLE_CLIENT_ID。"}), 503)

    try:
        claims = id_token.verify_oauth2_token(
            token, GoogleRequest(), audience=client_id
        )
    except Exception:
        return None, (jsonify({"error": "Google 登入憑證無效或已過期，請重新登入。"}), 401)

    if not claims.get("sub") or not claims.get("email_verified"):
        return None, (jsonify({"error": "無法驗證 Google 使用者身分。"}), 401)
    return claims, None


def _authenticated_claims():
    authorization = request.headers.get("Authorization", "")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        return None, (jsonify({"error": "請先使用 Google 登入。"}), 401)
    return _verify_google_token(token.strip())


def _owner_field():
    return os.getenv("MONGODB_OWNER_FIELD", "google_sub").strip() or "google_sub"


def _collection_documents(database, setting, default_name, google_sub):
    collection_name = os.getenv(setting, default_name).strip() or default_name
    owner_query = {_owner_field(): google_sub}
    documents = database[collection_name].find(owner_query).limit(500)
    return [_serialize(document) for document in documents]


def _load_user_data(claims):
    database = _get_database()
    google_sub = claims["sub"]
    return {
        "user": {
            "id": google_sub,
            "name": claims.get("name", ""),
            "email": claims.get("email", ""),
            "picture": claims.get("picture", ""),
        },
        "courses": _collection_documents(
            database, "MONGODB_COURSES_COLLECTION", "courses", google_sub
        ),
        "records": _collection_documents(
            database, "MONGODB_RECORDS_COLLECTION", "learning_records", google_sub
        ),
        "learningPlans": _collection_documents(
            database, "MONGODB_PLANS_COLLECTION", "learning_plans", google_sub
        ),
        "achievements": _collection_documents(
            database, "MONGODB_ACHIEVEMENTS_COLLECTION", "achievements", google_sub
        ),
    }


def _mongo_error_response(error):
    if isinstance(error, RuntimeError):
        message = str(error)
    else:
        message = "目前無法連線或讀取 MongoDB，請確認資料庫設定後再試。"
    return jsonify({"error": message}), 503


@api_bp.get("/config")
def public_config():
    return jsonify({"googleClientId": _google_client_id()})


@api_bp.post("/auth/google")
def sign_in_with_google():
    payload = request.get_json(silent=True) or {}
    credential = payload.get("credential")
    if not isinstance(credential, str) or not credential.strip():
        return jsonify({"error": "缺少 Google 登入憑證。"}), 400

    claims, error_response = _verify_google_token(credential.strip())
    if error_response:
        return error_response

    try:
        database = _get_database()
        user_field = os.getenv("MONGODB_GOOGLE_SUB_FIELD", "google_sub").strip()
        user_field = user_field or "google_sub"
        database[os.getenv("MONGODB_USERS_COLLECTION", "users")].update_one(
            {user_field: claims["sub"]},
            {
                "$set": {
                    "email": claims.get("email", ""),
                    "name": claims.get("name", ""),
                    "picture": claims.get("picture", ""),
                    "last_login_at": datetime.now(timezone.utc),
                },
                "$setOnInsert": {
                    user_field: claims["sub"],
                    "created_at": datetime.now(timezone.utc),
                },
            },
            upsert=True,
        )
        return jsonify(_load_user_data(claims))
    except (PyMongoError, RuntimeError) as error:
        return _mongo_error_response(error)


@api_bp.get("/me/data")
def get_current_user_data():
    claims, error_response = _authenticated_claims()
    if error_response:
        return error_response

    try:
        return jsonify(_load_user_data(claims))
    except (PyMongoError, RuntimeError) as error:
        return _mongo_error_response(error)


@api_bp.post("/me/learning-plans")
def save_learning_plan():
    claims, error_response = _authenticated_claims()
    if error_response:
        return error_response

    payload = request.get_json(silent=True) or {}
    topic = payload.get("topic")
    result = payload.get("result")
    if not isinstance(topic, str) or not isinstance(result, str) or not result.strip():
        return jsonify({"error": "學習計畫資料格式不正確。"}), 400

    plan = {
        _owner_field(): claims["sub"],
        "topic": topic.strip(),
        "result": result,
        "updatedAt": datetime.now(timezone.utc),
    }
    try:
        database = _get_database()
        collection = os.getenv("MONGODB_PLANS_COLLECTION", "learning_plans").strip()
        collection = collection or "learning_plans"
        inserted = database[collection].insert_one(plan)
        plan["_id"] = inserted.inserted_id
        return jsonify(_serialize(plan)), 201
    except (PyMongoError, RuntimeError) as error:
        return _mongo_error_response(error)


@api_bp.delete("/me/learning-plans/<plan_id>")
def delete_learning_plan(plan_id):
    claims, error_response = _authenticated_claims()
    if error_response:
        return error_response
    if not ObjectId.is_valid(plan_id):
        return jsonify({"error": "學習計劃 ID 格式不正確。"}), 400

    try:
        database = _get_database()
        owner_field = _owner_field()
        plan_collection_name = (
            os.getenv("MONGODB_PLANS_COLLECTION", "learning_plans").strip()
            or "learning_plans"
        )
        achievement_collection_name = (
            os.getenv("MONGODB_ACHIEVEMENTS_COLLECTION", "achievements").strip()
            or "achievements"
        )
        plan_collection = database[plan_collection_name]
        achievement_collection = database[achievement_collection_name]
        object_id = ObjectId(plan_id)
        owner_query = {owner_field: claims["sub"]}
        plan = plan_collection.find_one(
            {**owner_query, "_id": object_id}
        )
        if not plan:
            return jsonify({"error": "找不到這份學習計劃。"}), 404

        material_ids = set(
            re.findall(
                r"\[[^\]]+\]\((https?://[^\s)]+)\)",
                str(plan.get("result", "")),
            )
        )
        retained_plans = list(
            plan_collection.find(
                {**owner_query, "_id": {"$ne": object_id}},
                {"result": 1, "topic": 1},
            )
        )
        retained_by_material = {}
        for retained_plan in retained_plans:
            retained_links = re.findall(
                r"\[[^\]]+\]\((https?://[^\s)]+)\)",
                str(retained_plan.get("result", "")),
            )
            for material_id in retained_links:
                retained_by_material.setdefault(material_id, retained_plan)

        plan_id_values = [plan_id, object_id]
        achievement_query = {
            **owner_query,
            "$or": [
                {"planId": {"$in": plan_id_values}},
                {
                    "id": {"$in": list(material_ids)},
                    "planId": {"$exists": False},
                },
            ],
        }
        related_achievements = list(achievement_collection.find(achievement_query))
        removed_achievement_ids = []
        reassigned_achievements = []
        remove_document_ids = []

        for achievement in related_achievements:
            material_id = achievement.get("id", "")
            retained_plan = retained_by_material.get(material_id)
            if retained_plan:
                reassignment = {
                    "planId": str(retained_plan["_id"]),
                    "topic": retained_plan.get("topic", ""),
                }
                achievement_collection.update_one(
                    {"_id": achievement["_id"]}, {"$set": reassignment}
                )
                reassigned_achievements.append(
                    {"id": material_id, **reassignment}
                )
            else:
                remove_document_ids.append(achievement["_id"])
                if material_id:
                    removed_achievement_ids.append(material_id)

        if remove_document_ids:
            achievement_collection.delete_many(
                {"_id": {"$in": remove_document_ids}}
            )
        deleted_plan = plan_collection.delete_one(
            {"_id": object_id, **owner_query}
        )
        if deleted_plan.deleted_count != 1:
            return jsonify({"error": "這份學習計劃已不存在，請重新載入。"}), 404

        return jsonify(
            {
                "deletedPlanId": str(object_id),
                "removedAchievementIds": list(set(removed_achievement_ids)),
                "reassignedAchievements": reassigned_achievements,
            }
        )
    except (PyMongoError, RuntimeError) as error:
        return _mongo_error_response(error)


@api_bp.post("/me/achievements")
def save_achievement():
    claims, error_response = _authenticated_claims()
    if error_response:
        return error_response

    payload = request.get_json(silent=True) or {}
    material_id = payload.get("id")
    title = payload.get("title")
    href = payload.get("href")
    if not all(isinstance(value, str) and value.strip() for value in (material_id, title, href)):
        return jsonify({"error": "成就資料格式不正確。"}), 400

    achievement = {
        _owner_field(): claims["sub"],
        "id": material_id,
        "title": title.strip(),
        "href": href.strip(),
        "topic": payload.get("topic", ""),
        "completedAt": datetime.now(timezone.utc),
    }
    plan_id = payload.get("planId")
    if isinstance(plan_id, str) and plan_id.strip():
        achievement["planId"] = plan_id.strip()

    try:
        database = _get_database()
        collection = os.getenv("MONGODB_ACHIEVEMENTS_COLLECTION", "achievements").strip()
        collection = collection or "achievements"
        database[collection].update_one(
            {_owner_field(): claims["sub"], "id": material_id},
            {"$setOnInsert": achievement},
            upsert=True,
        )
        return jsonify(_serialize(achievement)), 201
    except (PyMongoError, RuntimeError) as error:
        return _mongo_error_response(error)
