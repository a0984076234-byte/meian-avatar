import json

from django.conf import settings
from django.http import HttpResponse
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .characters import CHARACTERS, DEFAULT_CHARACTER, public_model
from .providers import ProviderError, synthesize
from .services import answer_question


def character_id(data):
    value = data.get("character", DEFAULT_CHARACTER)
    return value if isinstance(value, str) else ""


def error(code, message, http_status=400):
    return Response({"error": {"code": code, "message": message}}, status=http_status)


class HealthView(APIView):
    def get(self, request):
        return Response({"status": "ok", "service": "meian-avatar", "version": "0.1.0"})


class CharacterListView(APIView):
    def get(self, request):
        return Response({
            "default": DEFAULT_CHARACTER,
            "results": [
                {"id": key, **public_model(profile), "morphs": profile["morphs"],
                 "examples": profile["examples"], "lang": profile["lang"]}
                for key, profile in CHARACTERS.items()
            ],
        })


class ModelInfoView(APIView):
    def get(self, request):
        profile = CHARACTERS.get(character_id(request.query_params))
        return Response(public_model(profile)) if profile else error("CHARACTER_NOT_FOUND", "Unknown character", 404)


class ChatView(APIView):
    def post(self, request):
        data = request.data
        question = data.get("question") if isinstance(data, dict) else None
        if not isinstance(question, str) or not question.strip() or len(question.strip()) > 1000:
            return error("INVALID_QUESTION", "Enter a question of 1 to 1000 characters")
        profile = CHARACTERS.get(character_id(data))
        if not profile:
            return error("CHARACTER_NOT_FOUND", "Unknown character", 404)
        return Response(answer_question(profile, question.strip(), data.get("history")))


class SpeechView(APIView):
    def post(self, request):
        data = request.data
        text = data.get("text") if isinstance(data, dict) else None
        if not isinstance(text, str) or not text.strip() or len(text.strip()) > 1500:
            return error("INVALID_TEXT", "Enter text of 1 to 1500 characters")
        profile = CHARACTERS.get(character_id(data))
        if not profile:
            return error("CHARACTER_NOT_FOUND", "Unknown character", 404)
        try:
            audio = synthesize(text.strip(), profile)
        except ProviderError:
            return error("TTS_FAILED", "Speech synthesis failed", 502)
        if audio is None:
            return Response({"provider": "browser"}, status=status.HTTP_200_OK)
        return HttpResponse(audio, content_type="audio/mpeg")


class SourceListView(APIView):
    def get(self, request, pk=None):
        profile = CHARACTERS.get(character_id(request.query_params))
        if not profile:
            return error("CHARACTER_NOT_FOUND", "Unknown character", 404)
        fields = ("id", "title", "quote", "source_name", "source_url", "tags")
        sources = [{key: source[key] for key in fields} for source in profile["sources"]]
        if pk is not None:
            match = next((source for source in sources if source["id"] == pk), None)
            return Response(match) if match else error("SOURCE_NOT_FOUND", "Unknown source", 404)
        return Response({"results": sources})


class TagListView(APIView):
    def get(self, request):
        profile = CHARACTERS.get(character_id(request.query_params))
        if not profile:
            return error("CHARACTER_NOT_FOUND", "Unknown character", 404)
        return Response({"results": [
            {"tag": tag, "enabled": True}
            for tag in sorted({tag for source in profile["sources"] for tag in source["tags"]})
        ]})


class ProjectListView(APIView):
    def get(self, request):
        path = settings.BASE_DIR.parent / "frontend/public/assets/data/projects.json"
        return Response({"results": json.loads(path.read_text(encoding="utf-8"))["results"]})
