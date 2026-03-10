from google import genai
from django.conf import settings
from django.utils import timezone
import os

class GeminiChatService:
    def __init__(self, user):
        self.user = user
        self.api_key = os.environ.get("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not found in environment")
        
        self.client = genai.Client(api_key=self.api_key)
        self.model_name = 'gemini-1.5-flash'
        self.daily_limit = 5000

    def reset_usage_if_needed(self):
        now = timezone.now()
        if self.user.last_token_reset.date() < now.date():
            self.user.daily_token_usage = 0
            self.user.last_token_reset = now
            self.user.save()

    def get_remaining_tokens(self):
        self.reset_usage_if_needed()
        return max(0, self.daily_limit - self.user.daily_token_usage)

    def chat(self, message, history=None):
        self.reset_usage_if_needed()
        
        if self.user.daily_token_usage >= self.daily_limit:
            return "Token limit reached for today. Please try again tomorrow.", 0

        # Construct configuration for the chat
        config = {'history': history or []}
        
        # Estimate tokens
        try:
            response = self.client.models.count_tokens(
                model=self.model_name,
                contents=message
            )
            prompt_tokens = response.total_tokens
        except:
            prompt_tokens = len(message) // 4 # Fallback estimation

        if self.user.daily_token_usage + prompt_tokens > self.daily_limit:
            return f"This message exceeds your remaining token limit ({self.get_remaining_tokens()} tokens left).", 0

        # Create chat session and send message
        chat = self.client.chats.create(model=self.model_name, config=config)
        response = chat.send_message(message)
        text_response = response.text
        
        try:
            resp_tokens_count = self.client.models.count_tokens(
                model=self.model_name,
                contents=text_response
            )
            response_tokens = resp_tokens_count.total_tokens
        except:
            response_tokens = len(text_response) // 4
            
        total_tokens = prompt_tokens + response_tokens
        self.user.daily_token_usage += total_tokens
        self.user.save()
        
        return text_response, total_tokens
