"""Narrate each slide with edge-tts (en-US-AndrewNeural), then stitch
slide PNG + narration into one MP4 with ffmpeg (imageio-ffmpeg binary)."""
import asyncio, os, subprocess, json
import edge_tts, imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__))
SL = os.path.join(HERE, "slides")
AU = os.path.join(HERE, "audio")
SEG = os.path.join(HERE, "seg")
os.makedirs(AU, exist_ok=True)
os.makedirs(SEG, exist_ok=True)
FF = imageio_ffmpeg.get_ffmpeg_exe()
VOICE = "en-US-AndrewNeural"

NARR = [
 "Welcome to the DATA-013 course project: the Flower Shop Database System. "
 "You will design and build a complete database for a flower shop, twice: "
 "once in PostgreSQL and once in SQLite, so you can compare two real "
 "database systems side by side.",

 "Part one is schema design. You create four related tables: Flowers, "
 "Customers, Orders, and Order Items. Each table needs a primary key, "
 "foreign keys linking it to the others, and constraints such as NOT NULL, "
 "DEFAULT, and UNIQUE. On the right you see an example: the Flowers table, "
 "with a serial primary key, a required name and price, and a stock value "
 "that defaults to zero.",

 "Part two is data manipulation. You fill the database with at least "
 "fifteen flowers, ten customers, twenty orders, and forty order items. "
 "Then you practice updates, like raising all red flower prices by ten "
 "percent, and deletions that keep referential integrity intact. Take "
 "before and after screenshots as your evidence.",

 "Part three is querying. You filter by price, city, and date ranges, "
 "aggregate with GROUP BY and HAVING, and combine tables with INNER and "
 "LEFT joins. The example on the right joins all four tables to compute "
 "each customer's total spending, keeping only customers who spent more "
 "than fifty dollars.",

 "Part four covers advanced SQL and reporting. You will use ORDER BY, "
 "DISTINCT, and LIMIT, combine queries with UNION, INTERSECT, and EXCEPT, "
 "handle NULL values, and write CASE expressions. The example builds a "
 "top-five report of best-selling flowers, labeling each one as premium "
 "or standard.",

 "Because you build everything twice, you can compare the two systems "
 "directly. For example, PostgreSQL enforces numeric types strictly, "
 "while SQLite's flexible typing can let a text value sneak into a price "
 "column. You close with ten reflection questions on when each system is "
 "the right choice.",

 "You submit your SQL scripts for both systems, screenshots organized by "
 "section, your report outputs, and the written comparison. Queries carry "
 "the most weight, at twenty-five percent. Good luck, and have fun "
 "building your flower shop.",
]

async def tts():
    for i, text in enumerate(NARR, 1):
        out = os.path.join(AU, f"n{i}.mp3")
        await edge_tts.Communicate(text, VOICE, rate="-4%").save(out)
        print("tts", i, os.path.getsize(out))

asyncio.run(tts())

def dur(path):
    r = subprocess.run([FF, "-i", path, "-f", "null", "-"],
                       capture_output=True, text=True)
    for line in r.stderr.splitlines():
        if "time=" in line:
            t = line.split("time=")[1].split(" ")[0]
            h, m, s = t.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 0.0

# per-slide segment: still image + narration + 0.7s tail pause
concat = []
total = 0.0
for i in range(1, len(NARR) + 1):
    a = os.path.join(AU, f"n{i}.mp3")
    d = dur(a) + 0.7
    total += d
    seg = os.path.join(SEG, f"s{i}.mp4")
    subprocess.run([FF, "-y", "-loop", "1", "-i",
                    os.path.join(SL, f"slide{i}.png"),
                    "-i", a, "-t", f"{d:.2f}",
                    "-vf", "format=yuv420p,scale=1280:720",
                    "-c:v", "libx264", "-preset", "medium", "-r", "30",
                    "-c:a", "aac", "-b:a", "160k", "-shortest" if False else "-t", f"{d:.2f}",
                    seg], capture_output=True)
    concat.append(f"file '{seg}'")
    print(f"seg {i}: {d:.1f}s")

lst = os.path.join(SEG, "list.txt")
open(lst, "w").write("\n".join(concat))
final = os.path.join(HERE, "data013-course-project-pilot.mp4")
subprocess.run([FF, "-y", "-f", "concat", "-safe", "0", "-i", lst,
                "-c", "copy", final], capture_output=True)
print(f"total {total:.1f}s -> {final} ({os.path.getsize(final)} bytes)")
