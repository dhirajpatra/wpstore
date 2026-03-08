from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .gemini_service import GeminiChatService
import json

@login_required
def chat_endpoint(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            message = data.get("message", "")
            history = data.get("history", [])
            
            if not message:
                return JsonResponse({"error": "Message is required"}, status=400)
                
            service = GeminiChatService(request.user)
            response_text, tokens_used = service.chat(message, history)
            
            return JsonResponse({
                "response": response_text,
                "tokens_used": tokens_used,
                "remaining_tokens": service.get_remaining_tokens()
            })
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
            
    return JsonResponse({"error": "POST required"}, status=405)
