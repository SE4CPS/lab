"""Generate 1280x720 slide HTML files for the DATA-013 course project
pilot video: task on the LEFT, answer SQL on the RIGHT (course deck
style: dark bg, UOP orange accent, dark terminal-like code panel)."""
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "slides")
os.makedirs(OUT, exist_ok=True)

CSS = """
* { margin:0; padding:0; box-sizing:border-box; }
body { width:1280px; height:720px; background:#191919; color:#eee;
       font-family:'Segoe UI', Arial, sans-serif; overflow:hidden; }
.wrap { width:100%; height:100%; padding:60px 70px 80px;
        display:flex; flex-direction:column; }
h1 { font-size:52px; color:#fff; margin-bottom:18px; }
h2 { font-size:40px; color:#fff; margin-bottom:26px; }
.accent { color:#FF671D; }
.sub { font-size:28px; color:#aaa; margin-bottom:8px; }
.cols { display:flex; gap:40px; flex:1; align-items:flex-start; }
.col { flex:1 1 0; min-width:0; }
ul { list-style:none; }
li { font-size:28px; line-height:1.7; padding-left:30px; position:relative; }
li:before { content:""; position:absolute; left:4px; top:0.68em;
            width:11px; height:11px; background:#FF671D; border-radius:3px; }
.code { background:#0a0a0a; border:1px solid #333; border-radius:10px;
        padding:22px 26px; font-family:Consolas, monospace; font-size:24px;
        line-height:1.55; white-space:pre; color:#d4d4d4; }
.code .k { color:#569cd6; font-weight:bold; }   /* SQL keyword */
.code .s { color:#ce9178; }                      /* string */
.code .n { color:#b5cea8; }                      /* number */
.code .c { color:#6a9955; font-style:italic; }   /* comment */
.pill { display:inline-block; background:#2a2a2a; border:2px solid #FF671D;
        border-radius:10px; padding:8px 18px; font-size:26px; margin:6px 10px 6px 0; }
.foot { position:absolute; bottom:24px; left:70px; font-size:20px; color:#777; }
.tag  { position:absolute; top:26px; right:70px; font-size:22px; color:#FF671D;
        font-weight:bold; }
.lbl { font-size:22px; color:#888; text-transform:uppercase;
       letter-spacing:1px; margin-bottom:10px; }
"""

def page(body, tag=""):
    return (f"<!DOCTYPE html><html><head><meta charset='utf-8'>"
            f"<style>{CSS}</style></head><body><div class='wrap'>{body}</div>"
            f"<div class='tag'>{tag}</div>"
            f"<div class='foot'>DATA-013 &middot; Introduction to SQL &middot; "
            f"University of the Pacific</div></body></html>")

def twocol(title, tasks, sql, tag, lbl_l="Your Task", lbl_r="Answer SQL"):
    lis = "".join(f"<li>{t}</li>" for t in tasks)
    return page(
        f"<h2>{title}</h2><div class='cols'>"
        f"<div class='col'><div class='lbl'>{lbl_l}</div><ul>{lis}</ul></div>"
        f"<div class='col'><div class='lbl'>{lbl_r}</div>"
        f"<div class='code'>{sql}</div></div></div>", tag)

slides = [
# 1 title
page("""
<div style="text-align:center; margin:auto;">
<div class='sub'>DATA-013 &middot; Course Project</div>
<h1>Flower Shop <span class='accent'>Database System</span></h1>
<div style="margin-top:30px;">
<span class='pill'>PostgreSQL</span>
<span class='pill'>SQLite</span>
</div>
<div class='sub' style="margin-top:32px;">One project, two database systems, built side by side</div>
</div>"""),
# 2 schema
twocol("Part 1: <span class='accent'>Schema Design</span>",
    ["4 tables: Flowers, Customers,<br>Orders, Order Items",
     "Primary and foreign keys",
     "NOT NULL, DEFAULT, UNIQUE",
     "5+ attributes per table"],
    """<span class='k'>CREATE TABLE</span> Flowers (
  flower_id <span class='k'>SERIAL PRIMARY KEY</span>,
  name  <span class='k'>TEXT NOT NULL</span>,
  color <span class='k'>TEXT</span>,
  price <span class='k'>NUMERIC</span>(6,2) <span class='k'>NOT NULL</span>,
  stock <span class='k'>INT DEFAULT</span> <span class='n'>0</span>
);""", "Part 1"),
# 3 data
twocol("Part 2: <span class='accent'>Data Manipulation</span>",
    ["Insert 15 flowers, 10 customers,<br>20 orders, 40 order items",
     "Update prices and stock",
     "Delete without breaking links"],
    """<span class='k'>INSERT INTO</span> Flowers
  (name, color, price, stock)
<span class='k'>VALUES</span> (<span class='s'>'Rose'</span>, <span class='s'>'red'</span>, <span class='n'>4.50</span>, <span class='n'>120</span>);

<span class='k'>UPDATE</span> Flowers
<span class='k'>SET</span> price = price * <span class='n'>1.10</span>
<span class='k'>WHERE</span> color = <span class='s'>'red'</span>;""", "Part 2"),
# 4 queries
twocol("Part 3: <span class='accent'>Querying</span>",
    ["Filter by price, city, date",
     "GROUP BY and HAVING",
     "INNER JOIN and LEFT JOIN",
     "EXISTS, IN, BETWEEN, LIKE"],
    """<span class='k'>SELECT</span> c.name,
       <span class='k'>SUM</span>(oi.qty * f.price) <span class='k'>AS</span> total
<span class='k'>FROM</span> Customers c
<span class='k'>JOIN</span> Orders o  <span class='k'>ON</span> o.cust_id = c.id
<span class='k'>JOIN</span> OrderItems oi <span class='k'>ON</span> oi.order_id = o.id
<span class='k'>JOIN</span> Flowers f <span class='k'>ON</span> f.id = oi.flower_id
<span class='k'>GROUP BY</span> c.name
<span class='k'>HAVING</span> <span class='k'>SUM</span>(oi.qty * f.price) > <span class='n'>50</span>;""", "Part 3"),
# 5 advanced
twocol("Part 4: <span class='accent'>Advanced SQL &amp; Reports</span>",
    ["ORDER BY, DISTINCT, LIMIT",
     "UNION, INTERSECT, EXCEPT",
     "NULL handling, CASE",
     "Top 5 best-selling flowers"],
    """<span class='k'>SELECT</span> f.name,
  <span class='k'>SUM</span>(oi.qty) <span class='k'>AS</span> sold,
  <span class='k'>CASE WHEN</span> f.price >= <span class='n'>5</span>
       <span class='k'>THEN</span> <span class='s'>'premium'</span>
       <span class='k'>ELSE</span> <span class='s'>'standard'</span> <span class='k'>END</span>
<span class='k'>FROM</span> Flowers f
<span class='k'>JOIN</span> OrderItems oi <span class='k'>ON</span> oi.flower_id = f.id
<span class='k'>GROUP BY</span> f.name, f.price
<span class='k'>ORDER BY</span> sold <span class='k'>DESC</span> <span class='k'>LIMIT</span> <span class='n'>5</span>;""", "Part 4"),
# 6 comparison
twocol("PostgreSQL <span class='accent'>vs.</span> SQLite",
    ["Same tasks, both systems",
     "Compare: types, constraints,<br>joins, NULL, dates, speed",
     "10 reflection questions"],
    """<span class='c'>-- PostgreSQL</span>
price <span class='k'>NUMERIC</span>(6,2)  <span class='c'>-- enforced</span>

<span class='c'>-- SQLite</span>
price <span class='k'>NUMERIC</span>      <span class='c'>-- flexible typing:</span>
<span class='c'>-- 'abc' can sneak in!</span>""",
    "Compare", lbl_r="Example Difference"),
# 7 submission
page("""
<h2><span class='accent'>Submission</span> &amp; Grading</h2>
<div class='cols'>
<div class='col'><div class='lbl'>You submit</div><ul>
<li>SQL scripts, both systems</li>
<li>Screenshots per section</li>
<li>Reports and written comparison</li>
</ul></div>
<div class='col'><div class='lbl'>Grading</div><ul>
<li>Queries 25%</li>
<li>Schema 20%, Data 20%,<br>Comparison 20%</li>
<li>Reports 15%</li>
</ul></div>
</div>""", "Submit"),
]

for i, html in enumerate(slides, 1):
    with open(os.path.join(OUT, f"slide{i}.html"), "w", encoding="utf-8") as f:
        f.write(html)
print(f"wrote {len(slides)} slides to {OUT}")
