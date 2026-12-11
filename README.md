# 💔 Celeb Studio

Faceless YouTube channel ke liye **male celebrities ki relationship history** videos —
rappers, actors, singers, musicians. 15–25 minute, voiceover storytelling, saal ba saal.

Har roz **dopahar 2 baje (Pakistan time)** Claude khud internet pe research karta hai,
SLOAN aur Ryan Neptune ke formula ke hisaab se topics score karta hai, aur **3 best topics**
ready rakhta hai. Aap subah bas kehte ho **"new topics"**.

Koi license key nahi, koi device lock nahi, koi paid API nahi. Sab open.

---

## Setup (ek dafa — Claude khud karta hai)

1. Ye repo Claude Code mein kholo (ya kaho: *"Clone and set up https://github.com/<you>/celeb-studio"*)
2. Claude se kaho: **"setup karo"** → woh `python tools/check_setup.py` chala kar jo missing hai install karega (yt-dlp, edge-tts).

Bas.

## Roz ka kaam

| Aap kehte ho | Kya hota hai |
|---|---|
| **new topics** | Aaj ke 3 topics: title (SLOAN style + Neptune style), score, kyun abhi, kyun lamba chalega, thumbnail idea |
| **video banao 2** | Topic #2 ka poora package: sourced research, 15–25 min script, 5 titles, thumbnail plan + AI prompt, description + chapters, shot list |
| **is ki voice banao** | Free voiceover MP3 + synced captions (.srt) |
| **ye video bana li** | `produced.md` mein log — dobara suggest nahi hoga |
| **research abhi karo** | Abhi isi waqt poori research |
| **report dikhao** | Aaj niche mein kya chal raha hai — poori khichdi |
| **subject dhoondo** | Library se 5 naye male subjects, competitor coverage ke saath |
| **library update karo** | SLOAN + Neptune ki saari videos dobara score |

## Library mein kya hai

- 📊 **SLOAN ki 2,263 + Ryan Neptune ki 151 videos**, har ek ka outlier score (`library/competitors/`)
- 🔥 **Top 200 viral videos** (`library/top_viral.csv`)
- 🧬 **VIRAL-DNA.md** — numbers ke saath: kaunsa format jeet raha hai
- 🔤 **TITLE-PATTERNS.md + VIRAL-KEYWORDS.md** — kaunse title formulas aur words outlier dete hain
- 🖼️ **30 thumbnail styles** + caption bank — har video ka thumbnail alag (random pick)
- 👤 **95 male subjects** ki index + har researched subject ki sourced relationship file
- 📰 **Roz ki research** `research/<date>/` mein — raw signals, poori report, top 3

## Qaide

- Video ka subject hamesha **mard** hai. Aurtein uski kahani ke chapters hain.
- **Kuch bhi ghara hua nahi.** Har fact ke saath source link. "Reported" / "alleged" sahi jagah.
- Jin pe criminal case chal raha hai (`legal: true`) — sirf court records aur verdicts.
- Kisi bachay (minor) ko focus nahi banana.
- News photos copyright waale ho sakte hain — `broll.md` mein har shot ke saath note hota hai.
