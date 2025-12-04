import os
from dotenv import load_dotenv

load_dotenv()

class Summarizer:
    def __init__(self):
        # روی موبایل از Gemini استفاده نمی‌کنیم
        pass
    
    def summarize(self, comments):
        if not comments:
            return "بدون نظر"
        
        return self.simple_summary(comments)
    
    def simple_summary(self, comments):
        # کلمات کلیدی مثبت و منفی
        positive = ["خوب", "عالی", "عالیه", "ممتاز", "عالیست", "پیشنهاد", "خریدم", "راضی", "عالیه"]
        negative = ["بد", "ضعیف", "خراب", "مشکل", "انتقاد", "ناراضی", "گارانتی", "بدترین"]
        
        pos = 0
        neg = 0
        neutral = 0
        
        for comment in comments:
            comment_lower = comment.lower()
            
            has_pos = any(word in comment_lower for word in positive)
            has_neg = any(word in comment_lower for word in negative)
            
            if has_pos and not has_neg:
                pos += 1
            elif has_neg and not has_pos:
                neg += 1
            else:
                neutral += 1
        
        # ساخت خلاصه
        total = len(comments)
        summary = "نظرات: " + str(total)
        
        if pos > 0:
            summary += " 👍" + str(pos)
        if neg > 0:
            summary += " 👎" + str(neg)
        if neutral > 0:
            summary += " 😐" + str(neutral)
        
        # نتیجه
        if pos > neg and pos > neutral:
            summary += " | ✅ اکثراً راضی"
        elif neg > pos and neg > neutral:
            summary += " | ⚠️ برخی انتقاد"
        elif total > 0:
            summary += " | 📊 نظرات ترکیبی"
        
        return summary

summarizer = Summarizer()
