"""Curated conversational knowledge packs, tone/intent analysis, and default AAC profile."""
from __future__ import annotations

import re
from typing import Any

# Default personal profile used by the caregiver / routine RAG assistant.
# Users can customize and save this from the Profile & Settings drawer.
DEFAULT_PROFILE: dict[str, Any] = {
    "name": "Alex",
    "drink_preferences": "Warm ginger tea or plain room-temperature water. I usually skip cold soda.",
    "food_preferences": "Soft meals like soup, oatmeal, or mashed potatoes. Mild seasoning, no peanuts.",
    "comfort_medical": "Please speak slowly and face me. My right shoulder sometimes aches in the afternoon. I prefer a light blanket.",
    "daily_routine": "Morning medicine at 8:30 AM, short walk or stretch at 11:00 AM, rest from 2:00 to 3:00 PM, dinner at 7:00 PM, evening medicine at 9:00 PM.",
    "emergency_contact": "My sister Priya (primary caregiver) — please call her if I seem unwell or ask for help.",
    "communication_style": "Short, warm, and clear replies.",
    "quick_needs": [
        "Yes, please.",
        "No, thank you.",
        "Please wait a moment.",
        "Could you repeat that slowly?",
        "I need help, please.",
        "Thank you so much.",
    ],
    "custom_phrases": [
        {"cue": "What would you like to drink?", "reply": "Warm ginger tea, please.", "tone": "Polite"},
        {"cue": "Do you want coffee or tea?", "reply": "Tea would be great, thanks.", "tone": "Polite"},
        {"cue": "Are you feeling any pain or discomfort?", "reply": "My right shoulder aches a little.", "tone": "Direct"},
        {"cue": "When do you take your medicine?", "reply": "At 8:30 AM and 9:00 PM.", "tone": "Direct"},
        {"cue": "Who should I call?", "reply": "Please call my sister Priya.", "tone": "Direct"},
        {"cue": "What would you like to eat?", "reply": "Something soft and mild, like soup.", "tone": "Polite"},
        {"cue": "Are you cold or warm?", "reply": "Could I have a light blanket, please?", "tone": "Polite"},
    ],
}

# Built-in AAC fallback pairs + socially nuanced replies
AAC_SAMPLES: list[tuple[str, str, str]] = [
    ("Do you want coffee or tea?", "Tea would be great, thanks.", "Cafe / home"),
    ("Do you want coffee or tea?", "Coffee, please.", "Cafe / home"),
    ("Do you want coffee or tea?", "Just water, thanks.", "Cafe / home"),
    ("Do you want coffee or tea?", "I'm okay for now, thank you.", "Cafe / home"),
    ("How are you feeling today?", "I'm feeling good today, thank you.", "Daily check-in"),
    ("How are you feeling today?", "A little tired, honestly.", "Daily check-in"),
    ("How are you feeling today?", "Better than yesterday!", "Daily check-in"),
    ("Are you feeling any pain?", "No pain right now, thanks.", "Caregiver / medical"),
    ("Are you feeling any pain?", "Yes, it hurts a little.", "Caregiver / medical"),
    ("Are you feeling any pain?", "Can we take a short break?", "Caregiver / medical"),
    ("Shall we go outside?", "Yes, I'd really like that.", "Daily routine"),
    ("Shall we go outside?", "Maybe a little later.", "Daily routine"),
    ("Did you sleep well?", "Pretty well, thanks.", "Morning routine"),
    ("Did you sleep well?", "Not really, I woke up a few times.", "Morning routine"),
    ("Wait, are you kidding me?", "No way! That's wild.", "Casual / social"),
    ("Wait, are you kidding me?", "Haha, I wish I was!", "Casual / social"),
    ("I had such a rough day at work.", "I'm really sorry to hear that.", "Supportive / social"),
    ("I had such a rough day at work.", "That sounds exhausting. Want to talk about it?", "Supportive / social"),
    ("I had such a rough day at work.", "Take a breather — you did your best.", "Supportive / social"),
    ("Do you need anything else?", "I'm all set, thank you.", "Caregiver / home"),
    ("Do you need anything else?", "Could you pass me some water?", "Caregiver / home"),
    ("Do you need anything else?", "Just a minute to rest, please.", "Caregiver / home"),
    ("Are you ready to leave?", "Almost ready, give me a minute.", "Daily routine"),
    ("Are you ready to leave?", "Yes, let's go!", "Daily routine"),
    ("Happy birthday!", "Thank you so much! That means a lot.", "Celebration"),
    ("Sorry I'm running late!", "No worries at all, take your time.", "Casual / social"),
    ("Sorry I'm running late!", "Thanks for letting me know.", "Casual / social"),
    ("What would you like for lunch?", "Something warm and light, please.", "Meals"),
    ("What would you like for lunch?", "Whatever is easiest works for me.", "Meals"),
]

# Meeting & Interview Co-Pilot knowledge entries
MEETING_PACK: list[dict[str, Any]] = [
    {
        "cue": "Can you tell me about yourself and your background?",
        "replies": [
            {"text": "I focus on building practical, user-centered solutions and collaborating closely across teams to ship measurable results.", "tone": "Direct", "reason": "Concise elevator pitch frame"},
            {"text": "I'd love to tailor this — would you like to hear more about my recent projects or how I approach problem-solving?", "tone": "Clarifying", "reason": "Keeps answer relevant to interviewer"},
            {"text": "Over the last few years I've learned to turn ambiguous goals into clear, reliable outcomes that teams can build on.", "tone": "Polite", "reason": "Highlights adaptability and ownership"},
        ],
        "followups": [
            "What does success look like in the first 90 days for this role?",
            "Which challenge is top of mind for the team right now?",
        ],
    },
    {
        "cue": "What is your biggest weakness or area for growth?",
        "replies": [
            {"text": "I sometimes dive too deep into perfecting details early, so I now time-box drafts and share work sooner for feedback.", "tone": "Direct", "reason": "Shows self-awareness plus concrete fix"},
            {"text": "I've been improving how proactively I delegate and communicate trade-offs before deadlines get tight.", "tone": "Polite", "reason": "Growth-oriented framing"},
            {"text": "Earlier in my career I hesitated to push back on unclear scope; now I ask clarifying questions upfront.", "tone": "Empathetic", "reason": "Demonstrates maturity and teamwork"},
        ],
        "followups": [
            "How does the team typically handle feedback and retrospectives?",
        ],
    },
    {
        "cue": "Why is this project behind schedule or delayed?",
        "replies": [
            {"text": "Let's focus on the blockers we can clear today. The main dependency is still open, and here's the shortest path to unblock it.", "tone": "Direct", "reason": "Solution-first accountability"},
            {"text": "Good flag — I can walk through what changed in scope and propose two options to protect our key milestone.", "tone": "Polite", "reason": "Calm under pressure, offers choices"},
            {"text": "To make sure we hit the must-haves on time, which part of the scope should we prioritize first?", "tone": "Clarifying", "reason": "Invites collaborative trade-off"},
        ],
        "followups": [
            "What is the hardest external deadline we need to protect?",
            "Can we phase the secondary items into the next sprint?",
        ],
    },
    {
        "cue": "The budget is too tight or this price is too high.",
        "replies": [
            {"text": "I understand budget is tight. If we look at impact, which outcome matters most so we can right-size the scope?", "tone": "Empathetic", "reason": "Validates concern without conceding value"},
            {"text": "We can definitely explore a phased rollout to start smaller and prove ROI before expanding.", "tone": "Direct", "reason": "Practical de-risking option"},
            {"text": "Could you share what budget range would feel comfortable for your team this quarter?", "tone": "Clarifying", "reason": "Uncovers real constraint"},
        ],
        "followups": [
            "What happens if we defer this problem another quarter?",
            "Who else needs to sign off on the revised scope?",
        ],
    },
    {
        "cue": "I disagree with this approach or direction.",
        "replies": [
            {"text": "I appreciate you raising that. What's the biggest risk you see with this option?", "tone": "Empathetic", "reason": "Lowers defensiveness and surfaces facts"},
            {"text": "Fair point — let's compare both approaches side by side against our top goal and timeline.", "tone": "Direct", "reason": "Anchors debate on shared criteria"},
            {"text": "That's a useful perspective. Could we run a quick small test to validate which works better?", "tone": "Polite", "reason": "Constructive, data-driven resolution"},
        ],
        "followups": [
            "What evidence would help us feel confident making the call today?",
        ],
    },
    {
        "cue": "Tell me about a time you handled conflict or a difficult teammate.",
        "replies": [
            {"text": "I asked for a quick 1-on-1 to understand their constraints first, then aligned on shared goals before deciding next steps.", "tone": "Empathetic", "reason": "Shows calm conflict resolution"},
            {"text": "Most disagreements come from misaligned priorities, so I write down the trade-offs and focus on the outcome.", "tone": "Direct", "reason": "Structured STAR setup"},
            {"text": "We resolved it by agreeing on clear owners and checkpoints so nobody felt blindsided.", "tone": "Polite", "reason": "Highlights clear communication"},
        ],
        "followups": [
            "How do cross-functional teams usually resolve priority clashes here?",
        ],
    },
    {
        "cue": "Do you have any questions for us?",
        "replies": [
            {"text": "What separates someone who does well in this role from someone who truly thrives?", "tone": "Follow-up", "reason": "Strong interview signal"},
            {"text": "What's the biggest opportunity or bottleneck the team expects to tackle next quarter?", "tone": "Direct", "reason": "Shows strategic curiosity"},
            {"text": "How do you measure quality and user impact on this team?", "tone": "Clarifying", "reason": "Connects work to outcomes"},
        ],
        "followups": [
            "What are the next steps and timeline in your process?",
        ],
    },
    {
        "cue": "What are the next steps and who owns this action item?",
        "replies": [
            {"text": "Let's recap: I'll send the summary with owners and target dates right after this call.", "tone": "Direct", "reason": "Locks in accountability"},
            {"text": "Before we wrap, is there any open risk we haven't assigned an owner to yet?", "tone": "Clarifying", "reason": "Prevents dropped follow-ups"},
            {"text": "Sounds great — let's check back in mid-week to confirm we're on track.", "tone": "Polite", "reason": "Clear follow-through cadence"},
        ],
        "followups": [
            "Does Wednesday afternoon work for a quick 15-minute check-in?",
        ],
    },
    {
        "cue": "That's a great idea, how should we move forward?",
        "replies": [
            {"text": "Let's draft a lightweight pilot first so we can gather real feedback within a week.", "tone": "Direct", "reason": "Maintains momentum with low risk"},
            {"text": "I'll share a one-page outline with goals, scope, and timeline by end of day.", "tone": "Polite", "reason": "Turns agreement into artifact"},
            {"text": "Who should we loop in early so there are no surprises during rollout?", "tone": "Clarifying", "reason": "Aligns stakeholders early"},
        ],
        "followups": [
            "What metric should we watch to know the pilot worked?",
        ],
    },
]

# Active Listening & Networking Wingman knowledge entries
NETWORKING_PACK: list[dict[str, Any]] = [
    {
        "cue": "Hi, nice to meet you! What do you do?",
        "replies": [
            {"text": "Great to meet you too! I work on [your field] — mostly helping make things simpler for people. How about you?", "tone": "Warm", "reason": "Friendly intro + easy pass-back"},
            {"text": "Lovely to meet you! How did you end up getting involved in this event?", "tone": "Follow-up", "reason": "Open question that feels natural"},
            {"text": "Nice to meet you! Lately I've been really excited about [topic]. What's keeping you busy these days?", "tone": "Playful", "reason": "Invites energy without jargon"},
        ],
        "followups": [
            "What part of your work surprises people the most?",
            "Have you been to many events like this before?",
        ],
    },
    {
        "cue": "How has your week or weekend been?",
        "replies": [
            {"text": "Pretty busy, in a good way! Did you get a chance to unwind at all?", "tone": "Warm", "reason": "Balances share + curiosity"},
            {"text": "Honestly, it flew by! Any highlight from your week?", "tone": "Playful", "reason": "Sparky, easy to answer"},
            {"text": "Nice and steady, thanks for asking. Anything fun coming up for you?", "tone": "Polite", "reason": "Light forward-looking prompt"},
        ],
        "followups": [
            "What's your favorite way to recharge after a long week?",
        ],
    },
    {
        "cue": "I just got back from a trip or vacation.",
        "replies": [
            {"text": "That sounds amazing! What was your favorite moment or meal there?", "tone": "Follow-up", "reason": "Prompts vivid stories"},
            {"text": "Oh, I'm jealous — was it more of a relaxing trip or an adventure?", "tone": "Playful", "reason": "Fun contrast question"},
            {"text": "Welcome back! Was it tough jumping straight back into normal routines?", "tone": "Empathetic", "reason": "Relatable transition comment"},
        ],
        "followups": [
            "Would you recommend visiting it to a first-timer?",
        ],
    },
    {
        "cue": "I'm a bit nervous or don't know many people here.",
        "replies": [
            {"text": "Me too, honestly! Glad we bumped into each other.", "tone": "Empathetic", "reason": "Instant warmth and relief"},
            {"text": "These rooms can feel intense at first. Want to check out the talks or grab a drink together?", "tone": "Warm", "reason": "Inclusive next step"},
            {"text": "You're definitely not the only one — what drew you to come tonight?", "tone": "Follow-up", "reason": "Shifts focus comfortably"},
        ],
        "followups": [
            "Is there a speaker or topic you're hoping to catch?",
        ],
    },
    {
        "cue": "I've been really stressed or overwhelmed lately.",
        "replies": [
            {"text": "That sounds really heavy. Are you getting any time at all to catch your breath?", "tone": "Empathetic", "reason": "Validates feeling before advising"},
            {"text": "I'm sorry it's been like that — I'm here to listen if you want to vent.", "tone": "Warm", "reason": "Safe, low-pressure support"},
            {"text": "Is there anything small I could take off your plate or help with?", "tone": "Polite", "reason": "Practical kindness"},
        ],
        "followups": [
            "Do you want advice right now, or just someone to listen?",
        ],
    },
    {
        "cue": "I'm switching careers or starting something new.",
        "replies": [
            {"text": "That takes real courage! What sparked the move?", "tone": "Warm", "reason": "Celebrates initiative + opens story"},
            {"text": "Oh, that's exciting! What's been the most fun part to learn so far?", "tone": "Follow-up", "reason": "Positive, engaging prompt"},
            {"text": "How's the transition feeling so far — exciting, scary, or both?", "tone": "Empathetic", "reason": "Shows genuine curiosity"},
        ],
        "followups": [
            "What kind of people or projects would be helpful for you to meet?",
        ],
    },
    {
        "cue": "It was great chatting, I should head out soon.",
        "replies": [
            {"text": "Same here! I really enjoyed talking with you — let's stay in touch.", "tone": "Warm", "reason": "Graceful, memorable close"},
            {"text": "Thanks for the great chat! Hope the rest of your evening goes well.", "tone": "Polite", "reason": "Respects their time"},
            {"text": "Good catch-up! Mind if we swap LinkedIn or a quick message sometime?", "tone": "Direct", "reason": "Easy low-friction follow-up"},
        ],
        "followups": [
            "I'll send over that link or recommendation we talked about!",
        ],
    },
    {
        "cue": "What are your hobbies or what do you do for fun?",
        "replies": [
            {"text": "I love unwinding with music, good food, and trying new side projects. How about you?", "tone": "Warm", "reason": "Easy to adapt and reciprocate"},
            {"text": "Lately I've been getting into learning new skills — any shows, books, or hobbies you're obsessed with?", "tone": "Playful", "reason": "Triggers enthusiastic replies"},
            {"text": "I keep it simple — walks, coffee, and catching up with friends. What's your go-to weekend plan?", "tone": "Follow-up", "reason": "Grounded and relatable"},
        ],
        "followups": [
            "How did you first get into that?",
        ],
    },
]

# Language Learner Packs with Casual / Polite / Formal tiers + phonetics
LANGUAGE_PACKS: dict[str, dict[str, Any]] = {
    "es": {
        "name": "Spanish",
        "locale": "es-ES",
        "entries": [
            {
                "cue": "¿Cómo estás? / How are you?",
                "meaning": "The partner is greeting you and asking how you are.",
                "replies": [
                    {"text": "¡Todo bien! ¿Y tú?", "tone": "Casual", "phonetic": "TOH-doh byehn! ee TOO?", "meaning": "All good! And you?"},
                    {"text": "Muy bien, gracias. ¿Y usted?", "tone": "Polite", "phonetic": "mwee byehn, GRAH-syahs. ee oo-STEHD?", "meaning": "Very well, thank you. And you?"},
                    {"text": "Excelente, muchas gracias por preguntar.", "tone": "Formal", "phonetic": "ehk-seh-LEHN-teh, MOO-chahs GRAH-syahs pohr preh-goon-TAHR", "meaning": "Excellent, thank you very much for asking."},
                ],
            },
            {
                "cue": "¿Qué te gustaría tomar? / Coffee or tea? / What would you like to drink?",
                "meaning": "They are offering you a drink.",
                "replies": [
                    {"text": "Un café, porfa.", "tone": "Casual", "phonetic": "oon kah-FEH, POHR-fah", "meaning": "A coffee, please."},
                    {"text": "Un té con agua, por favor.", "tone": "Polite", "phonetic": "oon teh kohn AH-gwah, pohr fah-VOHR", "meaning": "A tea and some water, please."},
                    {"text": "Si es posible, me encantaría un vaso de agua.", "tone": "Formal", "phonetic": "see ehs poh-SEE-bleh, meh ehn-kahn-tah-REE-ah oon VAH-soh deh AH-gwah", "meaning": "If possible, I would love a glass of water."},
                ],
            },
            {
                "cue": "Lo siento / Sorry I am late / Excuse me",
                "meaning": "They are apologizing or excusing themselves.",
                "replies": [
                    {"text": "¡No pasa nada!", "tone": "Casual", "phonetic": "noh PAH-sah NAH-dah", "meaning": "No worries!"},
                    {"text": "No te preocupes, todo bien.", "tone": "Polite", "phonetic": "noh teh preh-oh-KOO-pehs, TOH-doh byehn", "meaning": "Don't worry, all good."},
                    {"text": "No hay ningún problema, agradezco que avisara.", "tone": "Formal", "phonetic": "noh eye neen-GOON proh-BLEH-mah, ah-grah-DEHS-koh keh ah-vee-SAH-rah", "meaning": "No problem at all, I appreciate you letting me know."},
                ],
            },
            {
                "cue": "¿Puedes repetir más despacio? / I didn't understand",
                "meaning": "Useful when the conversation moves too quickly.",
                "replies": [
                    {"text": "¿Más despacio, porfa?", "tone": "Casual", "phonetic": "mahs dehs-PAH-syoh, POHR-fah?", "meaning": "Slower, please?"},
                    {"text": "¿Puede repetir eso, por favor?", "tone": "Polite", "phonetic": "PWEH-deh reh-peh-TEER EH-soh, pohr fah-VOHR?", "meaning": "Could you repeat that, please?"},
                    {"text": "Disculpe, ¿sería tan amable de hablar más despacio?", "tone": "Formal", "phonetic": "dees-KOOL-peh, seh-REE-ah tahn ah-MAH-bleh deh ah-BLAHR mahs dehs-PAH-syoh?", "meaning": "Excuse me, would you kindly speak more slowly?"},
                ],
            },
        ],
    },
    "fr": {
        "name": "French",
        "locale": "fr-FR",
        "entries": [
            {
                "cue": "Comment ça va ? / How are you?",
                "meaning": "The partner is greeting you warmly.",
                "replies": [
                    {"text": "Ça va super bien, et toi ?", "tone": "Casual", "phonetic": "sah vah soo-pehr byehn, eh twah?", "meaning": "Going super well, and you?"},
                    {"text": "Très bien, merci. Et vous ?", "tone": "Polite", "phonetic": "treh byehn, mehr-SEE. eh voo?", "meaning": "Very well, thanks. And you?"},
                    {"text": "Je vais très bien, je vous remercie.", "tone": "Formal", "phonetic": "zhuh veh treh byehn, zhuh voo ruh-mehr-SEE", "meaning": "I am very well, thank you."},
                ],
            },
            {
                "cue": "Vous voulez du café ou du thé ? / Drink offer",
                "meaning": "They are asking what you would like to drink.",
                "replies": [
                    {"text": "Un thé, merci !", "tone": "Casual", "phonetic": "uhn teh, mehr-SEE!", "meaning": "A tea, thanks!"},
                    {"text": "Juste de l'eau, s'il vous plaît.", "tone": "Polite", "phonetic": "zhoost duh loh, seel voo pleh", "meaning": "Just water, please."},
                    {"text": "Je prendrais volontiers un café, s'il vous plaît.", "tone": "Formal", "phonetic": "zhuh prahn-dreh voh-lohn-tyeh uhn kah-FEH, seel voo pleh", "meaning": "I would gladly have a coffee, please."},
                ],
            },
            {
                "cue": "Désolé pour le retard / Sorry",
                "meaning": "They are apologizing for being late or a small mistake.",
                "replies": [
                    {"text": "T'inquiète, pas de souci !", "tone": "Casual", "phonetic": "tahn-kyeht, pah duh soo-SEE!", "meaning": "Don't worry, no problem!"},
                    {"text": "Ce n'est rien du tout.", "tone": "Polite", "phonetic": "suh neh ryehn doo too", "meaning": "It's nothing at all."},
                    {"text": "Je vous en prie, ce n'est absolument pas grave.", "tone": "Formal", "phonetic": "zhuh voo zahn pree, suh neh ahb-soh-loo-mahn pah grahv", "meaning": "Please don't mention it, it's really not a problem."},
                ],
            },
        ],
    },
    "hi": {
        "name": "Hindi",
        "locale": "hi-IN",
        "entries": [
            {
                "cue": "Aap kaise hain? / How are you?",
                "meaning": "The partner is asking how you are doing.",
                "replies": [
                    {"text": "Main theek hoon, tum batao?", "tone": "Casual", "phonetic": "main theek hoon, tum bah-TAO?", "meaning": "I'm good, what about you?"},
                    {"text": "Main bilkul theek hoon, shukriya. Aap kaise hain?", "tone": "Polite", "phonetic": "main bil-kool theek hoon, shoo-KRI-yah. aap KAI-se hain?", "meaning": "I'm completely fine, thank you. How are you?"},
                    {"text": "Dhanyavaad, main bahut achha hoon. Aapka din kaisa chal raha hai?", "tone": "Formal", "phonetic": "dhun-yuh-vaad, main buh-hut ach-ha hoon. aap-ka din kai-sa chal ru-ha hai?", "meaning": "Thank you, I am very well. How is your day going?"},
                ],
            },
            {
                "cue": "Chai ya coffee lenge? / Do you want coffee or tea?",
                "meaning": "They are offering you tea or coffee.",
                "replies": [
                    {"text": "Chai chalegi, thanks!", "tone": "Casual", "phonetic": "chai chah-LEH-gee, thanks!", "meaning": "Tea works, thanks!"},
                    {"text": "Bas paani de dijiye, shukriya.", "tone": "Polite", "phonetic": "bus PAA-nee deh DEE-jee-yeh, shoo-KRI-yah", "meaning": "Just water please, thank you."},
                    {"text": "Agar suvidha ho, to ek cup adrak chai dena pasand karenge.", "tone": "Formal", "phonetic": "uh-gar soo-vi-dha ho, to ek cup uhd-ruk chai deh-na puh-sund kuh-ren-geh", "meaning": "If convenient, I'd appreciate a cup of ginger tea."},
                ],
            },
            {
                "cue": "Maaf kijiye, der ho gayi / Sorry I'm late",
                "meaning": "They are apologizing for a delay.",
                "replies": [
                    {"text": "Koi baat nahi, yaar!", "tone": "Casual", "phonetic": "KO-ee baat NUH-hee, yaar!", "meaning": "No worries at all, friend!"},
                    {"text": "Koi baat nahi, sab theek hai.", "tone": "Polite", "phonetic": "KO-ee baat NUH-hee, sub theek hai", "meaning": "No problem, everything's fine."},
                    {"text": "Bilkul chinta mat kijiye, aapne bata diya yehi achha hai.", "tone": "Formal", "phonetic": "bil-kool chin-ta mut kee-jee-yeh, aap-ne buh-ta di-ya yuh-hee ach-ha hai", "meaning": "Please don't worry at all, glad you let me know."},
                ],
            },
        ],
    },
    "de": {
        "name": "German",
        "locale": "de-DE",
        "entries": [
            {
                "cue": "Wie geht es dir? / How are you?",
                "meaning": "The partner is greeting you.",
                "replies": [
                    {"text": "Alles super, und dir?", "tone": "Casual", "phonetic": "AH-les ZOO-per, oont deer?", "meaning": "All great, and you?"},
                    {"text": "Mir geht es gut, danke. Und Ihnen?", "tone": "Polite", "phonetic": "meer gayt es goot, DAHN-keh. oont EE-nen?", "meaning": "I'm doing well, thank you. And you?"},
                    {"text": "Vielen Dank der Nachfrage, mir geht es ausgezeichnet.", "tone": "Formal", "phonetic": "FEE-len dahnk dehr NAHKH-frah-geh, meer gayt es OWS-geh-tsyk-net", "meaning": "Thank you for asking, I am doing wonderfully."},
                ],
            },
            {
                "cue": "Möchtest du Kaffee oder Tee? / Coffee or tea?",
                "meaning": "They are offering you a drink.",
                "replies": [
                    {"text": "Einen Tee bitte!", "tone": "Casual", "phonetic": "EYE-nen tay BIH-teh!", "meaning": "A tea please!"},
                    {"text": "Nur Wasser, vielen Dank.", "tone": "Polite", "phonetic": "noor VAH-ser, FEE-len dahnk", "meaning": "Just water, many thanks."},
                    {"text": "Ich hätte sehr gerne eine Tasse Tee, vielen Dank.", "tone": "Formal", "phonetic": "ikh HEH-teh zehr GEHR-neh EYE-neh TAH-seh tay, FEE-len dahnk", "meaning": "I would very much like a cup of tea, thank you."},
                ],
            },
        ],
    },
    "ja": {
        "name": "Japanese",
        "locale": "ja-JP",
        "entries": [
            {
                "cue": "お元気ですか？ / How are you?",
                "meaning": "They are greeting you politely.",
                "replies": [
                    {"text": "元気だよ！そっちは？", "tone": "Casual", "phonetic": "GEN-kee dah-yo! SOHT-chee wah?", "meaning": "Doing great! How about you?"},
                    {"text": "元気です、ありがとうございます。", "tone": "Polite", "phonetic": "GEN-kee des, ah-ree-gah-TOH goh-zigh-MAHS", "meaning": "I'm well, thank you very much."},
                    {"text": "おかげさまで元気に過ごしております。", "tone": "Formal", "phonetic": "oh-kah-geh sah-mah-deh GEN-kee nee soo-goh-shee-teh oh-ree-MAHS", "meaning": "Thanks to you, I am keeping very well."},
                ],
            },
            {
                "cue": "コーヒーか紅茶はいかがですか？ / Coffee or tea?",
                "meaning": "They are offering coffee or tea.",
                "replies": [
                    {"text": "お茶をもらえる？", "tone": "Casual", "phonetic": "oh-CHAH oh moh-rah-eh-roo?", "meaning": "Can I get tea?"},
                    {"text": "お水をお願いします。", "tone": "Polite", "phonetic": "oh-MEE-zoo oh oh-neh-gigh shee-MAHS", "meaning": "Water, please."},
                    {"text": "恐れ入りますが、温かいお茶をいただけますか。", "tone": "Formal", "phonetic": "oh-soh-reh ee-ree-mahs gah, ah-tah-tah-KIGH oh-CHAH oh ee-tah-dah-keh-mahs kah", "meaning": "Excuse me, could I kindly have some warm tea?"},
                ],
            },
        ],
    },
}

# One-click demo scenarios shown in the UI
SCENARIOS: dict[str, list[str]] = {
    "aac": [
        "Do you want coffee or tea?",
        "Are you feeling any pain today?",
        "When do you take your medicine?",
        "I had such a rough day at work.",
        "Wait, are you kidding me?",
        "Shall we go outside for a bit?",
        "Who should I call if you need help?",
    ],
    "meeting": [
        "Why is this project behind schedule?",
        "The budget is too tight for this proposal.",
        "I disagree with this approach.",
        "Can you tell me about your background?",
        "What is your biggest weakness?",
        "Do you have any questions for us?",
    ],
    "networking": [
        "Hi, nice to meet you! What do you do?",
        "I just got back from a trip to the mountains!",
        "I'm a bit nervous, I don't know anyone here.",
        "How has your week been?",
        "I'm thinking about switching careers.",
    ],
    "language": [
        "How are you?",
        "Do you want coffee or tea?",
        "Sorry I am late!",
        "Could you repeat that slowly?",
    ],
}


def analyze_utterance(text: str) -> dict[str, Any]:
    """Fast, transparent rule-based emotion, intent, and keyword detection."""
    clean = text.strip()
    low = clean.lower()

    # Stopwords for lightweight keyword extraction
    stop = {
        "the", "and", "for", "with", "that", "this", "from", "have", "what", "when",
        "where", "would", "could", "should", "your", "you", "are", "was", "were",
        "about", "into", "just", "like", "want", "need", "some", "any", "did", "can",
        "how", "why", "will", "not", "yes", "but", "they", "them", "been", "too",
    }
    words = [w for w in re.findall(r"[a-zA-ZÀ-ÿ']+", low) if len(w) >= 3 and w not in stop]
    keywords = list(dict.fromkeys(words))[:4]

    is_question = "?" in clean or bool(re.match(r"^(do|does|did|are|is|was|were|can|could|would|should|will|shall|what|when|where|who|why|how|have|has)\b", low))

    emotion = "Neutral"
    intent = "Statement"
    tip = "Pick the response that feels most natural, or edit one word before speaking."
    confidence = 0.68

    if any(k in low for k in ["pain", "hurt", "sick", "doctor", "medicine", "help", "emergency", "dizzy", "fever"]):
        emotion = "Concerned / Care"
        intent = "Health / Support"
        tip = "Clear, direct answers help caregivers act quickly."
        confidence = 0.90
    elif any(k in low for k in ["rough day", "stressed", "overwhelmed", "upset", "sad", "tired", "worried", "nervous", "sorry", "bad news", "miss"]):
        emotion = "Sensitive / Emotional"
        intent = "Empathy Check"
        tip = "Acknowledge their feeling warmly before offering advice."
        confidence = 0.87
    elif any(k in low for k in ["kidding", "joke", "funny", "haha", "lol", "crazy", "awesome", "amazing", "happy birthday", "congrats", "excited", "trip", "vacation"]):
        emotion = "Playful / Upbeat"
        intent = "Social / Sharing"
        tip = "Match their energy with a light or enthusiastic reply."
        confidence = 0.84
    elif any(k in low for k in ["behind schedule", "budget", "too high", "disagree", "urgent", "problem", "issue", "deadline", "risk", "wrong"]):
        emotion = "Direct / Tense"
        intent = "Objection / Challenge"
        tip = "Stay calm, validate the constraint, and steer toward a clear option."
        confidence = 0.86
    elif " or " in low and is_question:
        emotion = "Warm / Helpful"
        intent = "Choice / Offer"
        tip = "Choose one option directly, ask for an alternative, or say you need a moment."
        confidence = 0.92
    elif is_question:
        emotion = "Curious"
        intent = "Question"
        tip = "Give a short answer first; you can add detail or ask a follow-up."
        confidence = 0.82
    elif any(k in low for k in ["hi", "hello", "hey", "nice to meet", "good morning", "good evening", "welcome"]):
        emotion = "Warm / Friendly"
        intent = "Greeting"
        tip = "Return the greeting warmly and invite the next turn."
        confidence = 0.88

    return {
        "emotion": emotion,
        "intent": intent,
        "confidence": confidence,
        "tip": tip,
        "keywords": keywords,
    }


def classify_reply_tone(reply: str) -> str:
    """Assign a clean, human-friendly tone badge to dataset replies."""
    low = reply.strip().lower()
    words = len(low.split())
    if any(k in low for k in ["sorry", "hope you", "understand", "sounds", "here for you", "take your time", "no worries"]):
        return "Empathetic"
    if any(k in low for k in ["haha", "no way", "yay", "awesome", "love that", "fun", "!"]):
        return "Playful"
    if any(k in low for k in ["please", "thank", "thanks", "appreciate", "kind"]):
        return "Polite"
    if "?" in low:
        return "Follow-up"
    if words <= 5:
        return "Short"
    return "Direct"
