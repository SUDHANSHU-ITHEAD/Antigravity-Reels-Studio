#!/usr/bin/env python3
"""Generate natural Hinglish documentary narration per chapter using edge-tts.

Outputs per-chapter WAV (48kHz stereo PCM_16), MP3, and exact measured
timing manifest (`narration_manifest.json`) so video scenes lock frame-accurately
to real spoken durations plus cinematic breathing pauses.
"""
import asyncio
import json
import subprocess
from pathlib import Path
import edge_tts

STUDIO = Path(__file__).resolve().parent.parent
VOICE_DIR = STUDIO / "FILM" / "AUDIO" / "VOICE"
VOICE_NAME = "hi-IN-MadhurNeural"  # Natural warm Indian male educator voice; handles Hinglish cleanly
RATE = "+7%"
PITCH = "-1Hz"

# Each chapter: (id, chapter_title, pre_pad_sec, post_pad_sec, narration_text)
# Text uses natural Hinglish written clearly for crisp neural pronunciation.
CHAPTERS = [
    (
        "ch01_hook",
        "01. THE HOOK",
        2.2,
        2.8,
        (
            "Ek minute ruko... aur ek honest sawaal ka jawab do. "
            "Kya kabhi aisa hua hai ki aapne ek coding tutorial dekha, bilkul exact code copy kiya, "
            "Enter dabaya... aur program chal gaya? "
            "Us moment mein ek ajeeb si khushi hoti hai. Lagta hai, haan yaar, mujhe coding aa gayi. "
            "Lekin phir aap usi code mein sirf ek chhota sa change karte ho... "
            "aur screen par laal rang ka ek error aa jaata hai. "
            "Aur achanak, poora confidence zero ho jaata hai. "
            "Kyun? Kyunki problem code mein nahi thi. "
            "Problem is baat mein thi ki humne code dekha tha... samjha nahi tha."
        ),
    ),
    (
        "ch02_reality",
        "02. THE REALITY OF LEARNING",
        1.4,
        2.6,
        (
            "Aaj ke time mein resources ki koi kami nahi hai. "
            "YouTube par hazaaron videos hain, Artificial Intelligence seconds mein poora code likh deta hai, "
            "aur har koi kehta hai — bas tees din mein developer ban jao. "
            "Lekin reality thodi alag hai. "
            "Jab aap bina samjhe sirf syntax yaad karte ho, ya tutorial pause karke line by line copy karte ho, "
            "toh aap programming nahi seekh rahe hote... aap sirf typing practice kar rahe hote ho. "
            "Real world mein koi fixed script nahi hoti. "
            "Wahan ek requirement badalti hai, ek edge case aata hai, ek bug screen ke saamne khada ho jaata hai. "
            "Aur us waqt yaad kiya hua syntax nahi... aapki thinking kaam aati hai. "
            "Sach yeh hai ki error aana failure nahi hai. "
            "Bina error samjhe aage badh jaana — woh asli gap hai."
        ),
    ),
    (
        "ch03_why",
        "03. WHY CODECLASSROOM EXISTS",
        1.4,
        2.6,
        (
            "Isi gap ko khatam karne ke liye bana hai — CodeClassroom. "
            "Humne ek simple si baat notice ki: zyada tar learners lazy nahi hote, aur na hi unka dimaag weak hota hai. "
            "Unhe bas sahi tareeqe se explain nahi kiya gaya. "
            "Traditional classrooms mein speed zyada hoti hai, ya sirf theory bhar di jaati hai. "
            "Aur online, ya toh bilkul superficial shortcuts milte hain, ya phir seedha heavy jargon fek diya jaata hai. "
            "CodeClassroom ka goal simple hai: aapko ratta nahi marwana, aapko genuinely capable banana. "
            "Ek aisa platform jo classrooms ki chaar deewaron se bahar jakar aapko concept, logic, "
            "aur real-world skills sikhaye — bina unnecessary hype ke. "
            "Yahan har concept ka reason pehle aata hai, aur code baad mein."
        ),
    ),
    (
        "ch04_method",
        "04. A DIFFERENT WAY TO LEARN",
        1.4,
        2.8,
        (
            "Toh hum sikhate kaise hain? "
            "CodeClassroom par koi bhi topic ek single formula par nahi chalta — woh ek complete journey hoti hai, "
            "six connected stages mein. "
            "Pehla stage hai: Understand. Kisi bhi concept se pehle, uska why samjho. Yeh exist hi kyun karta hai? "
            "Doosra: Visualise. Dimaag text se zyada images yaad rakhta hai. "
            "Isliye hum abstract logic ko animations aur mental models mein badalte hain. "
            "Teesra: Explore. Agar main yeh value badal doon toh kya hoga? "
            "Yeh curiosity hi ek beginner ko thinker banati hai. "
            "Chautha: Implement. Ab haath se real code likho. Apni keyboard par, apni galtiyon ke saath. "
            "Paanchva: Debug. Jab code toote — aur woh zaroor tootega — tab ghabrana nahi hai. "
            "Error message padhna hai, trace karna hai, root cause dhoondhna hai. "
            "Aur chhatha stage: Build. Sab kuch jodkar ek aisi cheez banao jo sach mein kaam karti ho. "
            "Jab yeh chhah stages ek saath judte hain, tab coding scary nahi lagti... "
            "tab coding bilkul logical lagne lagti hai."
        ),
    ),
    (
        "ch05_proof",
        "05. SEE HOW WE TEACH",
        1.4,
        3.0,
        (
            "Chalo, sirf baatein nahi karte — ek real example se dekhte hain ki CodeClassroom par "
            "ek chhota sa concept bhi kaise sikhaya jaata hai. "
            "Maan lo aapne Python mein yeh teen simple lines likhin: "
            "age equals sixteen, message equals quotes mein Age colon space, plus age, aur print message. "
            "Insaan isko padhega toh turant samajh jayega ki matlab hai Age sixteen. "
            "Lekin ab isey asli Python 3.12 mein run karke dekhte hain. "
            "Error aaya: TypeError — can only concatenate string, not integer, to string. "
            "Aam tutorial yahan bolega — bas str function laga do, chal jayega. "
            "Lekin CodeClassroom par hum rukte hain aur andar jhaankte hain. "
            "Memory mein sixteen ek integer hai — ek number, jisse aap math kar sakte ho. "
            "Aur Age colon space ek string hai — text characters ka ek sequence. "
            "Dono ka type bilkul alag hai. "
            "Python ke liye yeh bilkul waisa hai jaise ek number ko ek sentence ke saath seedhe jod dena. "
            "Isliye Python guess karne ke bajaye honestly ruk jaata hai. "
            "Ab dekho str of age kya karta hai. "
            "Yeh age ki value ko memory mein bina badle uska ek string version bana deta hai: quotes mein sixteen. "
            "Ab dono taraf strings hain — text plus text. "
            "Chalo, ab phir se real Python mein run karte hain... aur dekho output: Age 16. "
            "Dekha? Sirf teen letters add karne se zyada important tha yeh samajhna ki Python types ko kaise dekhta hai. "
            "Ek baar yeh mental model ban gaya, toh future mein hazaar errors aap khud solve kar loge."
        ),
    ),
    (
        "ch06_journey",
        "06. FROM BEGINNER TO BUILDER",
        1.4,
        2.6,
        (
            "Hamara pehla flagship programme Python ke saath shuru hota hai — isliye nahi ki Python trendy hai, "
            "balki isliye ki Python aapko sochna sikhata hai, syntax ke unnecessary noise ke bina. "
            "Is journey mein hum step by step aage badhte hain: "
            "Variables, memory aur data types ki mazboot foundation. "
            "Conditions aur loops ke through real decision-making logic. "
            "Lists, dictionaries aur data structures jo real information organize karte hain. "
            "Functions aur object-oriented thinking jo messy code ko clean, scalable systems mein badalti hai. "
            "Files, databases, real errors, aur systematic debugging habits. "
            "Aur finally, chhote ideas ko working projects mein transform karna — "
            "jaise ek real expense tracker, ek automation script, ya ek interactive software tool jo aapke daily kaam aaye. "
            "Har chapter pichhle chapter par build hota hai, taaki aapko kabhi feel na ho ki aap hawa mein jump kar rahe ho. "
            "Aap sirf code read nahi karte — aap beginner se builder bante ho."
        ),
    ),
    (
        "ch07_beyond",
        "07. BEYOND PYTHON",
        1.4,
        2.8,
        (
            "Lekin ek zaroori baat yaad rakhna... CodeClassroom sirf ek Python channel nahi hai. "
            "Python hamari shuruat hai — hamara pehla flagship pillar. "
            "Hamara vision isse kahin bada hai. "
            "Hum ek aisa modern education aur skill development ecosystem bana rahe hain jahan aane wale waqt mein "
            "aap explore kar sakoge Data Science, Web Development, Artificial Intelligence, "
            "core Computer Science thinking, aur practical career skills — bilkul usi concept-first clarity ke saath. "
            "Technology badalti rahegi. Naye tools, naye frameworks, naye AI models aate rahenge. "
            "Lekin ek cheez kabhi obsolete nahi hoti: seekhne ka sahi tareeka, "
            "aur complex problems ko tod kar samajhne ki ability. "
            "CodeClassroom aapko sirf aaj ke tools nahi — kal ke liye strong foundations dena chahta hai."
        ),
    ),
    (
        "ch08_commitment",
        "08. OUR COMMITMENT",
        1.2,
        2.4,
        (
            "Hum koi overnight shortcut nahi bech rahe. "
            "Hum aapko yeh vaada nahi karenge ki ek video dekhkar sab kuch aa jayega. "
            "Jo vaada hum zaroor kar sakte hain, woh yeh hai: "
            "Har lesson honest hoga. Har concept clarity ke saath explain hoga. "
            "Har error ko hum chhupayenge nahi — balki usse seekhna sikhayenge. "
            "Chahe aap apni bilkul pehli line of code likh rahe ho, ya apne fundamentals ko phir se mazboot kar rahe ho... "
            "aap is learning journey mein akele nahi ho."
        ),
    ),
    (
        "ch09_reveal",
        "09. BRAND REVEAL",
        1.5,
        6.5,
        (
            "Kyunki asli education sirf marks ya certificates ke baare mein nahi hoti. "
            "Woh is baare mein hoti hai ki aap kya samajhte ho... kya build kar sakte ho... aur kitna confident feel karte ho. "
            "Toh chalo, milkar ek nayi shuruat karte hain. "
            "Agar yeh vision aapke dil ko chhoo gaya hai, toh is video ko like karo, apne doston ke saath share karo, save karo... "
            "aur CodeClassroom ko subscribe karke ready ho jao, kyunki agle episode se hum real Python foundations shuru kar rahe hain. "
            "Welcome to CodeClassroom. Learn Beyond Classrooms."
        ),
    ),
]


def get_duration(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ], text=True).strip()
    return float(out)


async def synth_one(cid: str, title: str, pre_pad: float, post_pad: float, text: str) -> dict:
    mp3_path = VOICE_DIR / f"{cid}.mp3"
    wav_path = VOICE_DIR / f"{cid}.wav"
    padded_wav = VOICE_DIR / f"{cid}_padded.wav"

    comm = edge_tts.Communicate(text=text, voice=VOICE_NAME, rate=RATE, pitch=PITCH)
    await comm.save(str(mp3_path))

    # Convert to 48kHz stereo WAV
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(mp3_path),
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(wav_path),
    ], check=True)
    raw_dur = get_duration(wav_path)

    # Add cinematic pre/post silence pads cleanly
    total_dur = pre_pad + raw_dur + post_pad
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi", "-t", f"{pre_pad:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
        "-i", str(wav_path),
        "-f", "lavfi", "-t", f"{post_pad:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
        "-filter_complex", "[0:a][1:a][2:a]concat=n=3:v=0:a=1[out]",
        "-map", "[out]", "-c:a", "pcm_s16le", str(padded_wav),
    ], check=True)
    padded_dur = get_duration(padded_wav)
    print(f"[OK] {cid}: raw={raw_dur:.2f}s | padded={padded_dur:.2f}s | words={len(text.split())}")
    return {
        "id": cid,
        "title": title,
        "voice": VOICE_NAME,
        "pre_pad_sec": pre_pad,
        "post_pad_sec": post_pad,
        "raw_duration_sec": round(raw_dur, 3),
        "padded_duration_sec": round(padded_dur, 3),
        "word_count": len(text.split()),
        "mp3_path": str(mp3_path),
        "wav_path": str(wav_path),
        "padded_wav_path": str(padded_wav),
        "text": text,
    }


async def main() -> None:
    VOICE_DIR.mkdir(parents=True, exist_ok=True)
    entries = []
    t_cursor = 0.0
    for cid, title, pre, post, text in CHAPTERS:
        info = await synth_one(cid, title, pre, post, text)
        info["start_sec"] = round(t_cursor, 3)
        t_cursor += info["padded_duration_sec"]
        info["end_sec"] = round(t_cursor, 3)
        entries.append(info)

    manifest = {
        "voice": VOICE_NAME,
        "rate": RATE,
        "pitch": PITCH,
        "total_words": sum(e["word_count"] for e in entries),
        "total_duration_sec": round(t_cursor, 3),
        "total_mmss": f"{int(t_cursor // 60)}:{int(t_cursor % 60):02d}",
        "chapters": entries,
    }
    mpath = VOICE_DIR / "narration_manifest.json"
    mpath.write_text(json.dumps(manifest, indent=2, ensure_ascii=False))
    print(f"\n=== NARRATION COMPLETE: {manifest['total_words']} words | {manifest['total_mmss']} ({t_cursor:.2f}s) ===")


if __name__ == "__main__":
    asyncio.run(main())
