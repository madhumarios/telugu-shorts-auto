import os
import json
import asyncio
import feedparser
import edge_tts
from google import genai

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

def get_trending_topic():
    feed = feedparser.parse("https://trends.google.com/trending/rss?geo=IN")
    if feed.entries:
        return feed.entries[0].title
    return "natural pest control in tomato farming"

def generate_script(topic):
    prompt = f"""
    Topic: {topic}
    Write an original 60-second Telugu YouTube Shorts script in storytelling-to-science format:
    Hook -> Twist -> Real Science Mechanism -> Disclaimer -> Comment Question.
    Do NOT copy any existing video. Use natural spoken Telugu.
    Return ONLY valid JSON with keys: title, script, description, tags.
    """
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config={"response_mime_type": "application/json"}
    )
    return json.loads(response.text)

async def create_voiceover(text, output_file="voice.mp3"):
    communicate = edge_tts.Communicate(text, "te-IN-MohanNeural")
    await communicate.save(output_file)

if __name__ == "__main__":
    topic = get_trending_topic()
    print("Trending Topic:", topic)

    data = generate_script(topic)
    print("Title:", data["title"])

    with open("short_meta.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    asyncio.run(create_voiceover(data["script"]))
    print("Saved short_meta.json and voice.mp3")
