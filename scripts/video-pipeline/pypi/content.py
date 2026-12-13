"""Slide + narration content for the PyPI package videos.

Every command and every output block in here was captured from a real
run against the published package in a throwaway venv - nothing is
illustrative. One privacy edit: the inventory demo is filtered to
`python` and uses `--machine demo-host`, so no real hostname or
endpoint-security version appears on screen.
"""

K = lambda s: f"<span class='k'>{s}</span>"      # command / keyword
S = lambda s: f"<span class='s'>{s}</span>"      # string
N = lambda s: f"<span class='n'>{s}</span>"      # number
C = lambda s: f"<span class='c'>{s}</span>"      # comment
P = lambda s: f"<span class='p'>{s}</span>"      # punctuation / dim
O = lambda s: f"<span class='o'>{s}</span>"      # output field
H = lambda s: f"<span class='hl'>{s}</span>"     # highlight

DOL = P("$") + " "


# --------------------------------------------------------------- 1 ----
inventory = {
    "key": "releasetrain-inventory",
    "name": "releasetrain-inventory",
    "version": "0.3.0",
    "pypi": "https://pypi.org/project/releasetrain-inventory/",
    "github": "https://github.com/SE4CPS/releasetrain-inventory",
    "foot": "releasetrain &middot; pypi.org/project/releasetrain-inventory "
            "&middot; github.com/SE4CPS/releasetrain-inventory",
    "title": "releasetrain-inventory: see every app on the machine (SBOM in one command)",
    "slides": [
        {"kind": "title",
         "eyebrow": "Python package &middot; pip install releasetrain-inventory",
         "title": "releasetrain-<span class='accent'>inventory</span>",
         "pills": ["stdlib only", "Windows / macOS / Linux", "CycloneDX + SPDX"],
         "sub": "You cannot patch what you cannot see."},

        {"title": "The problem: <span class='accent'>no single list</span>",
         "left": [("A patch plan needs an inventory", 2),
                  ("pip and npm see libraries, not apps", 2),
                  ("Installed apps hide in three places", 3),
                  ("One command, every platform", 4)],
         "right": [{"label": "Where installed software hides", "rv": 3,
                    "lines": [C("# Windows"),
                              "  registry uninstall keys",
                              "",
                              C("# macOS"),
                              "  /Applications bundles",
                              "",
                              C("# Linux"),
                              "  .desktop launchers, apt / dnf / pacman"]}]},

        {"title": "Install and run",
         "left": [("Pure standard library", 2),
                  ("No config, no API key", 2),
                  ("Prints a plain table", 3)],
         "wide": True,
         "right": [{"label": "Terminal", "rv": 3, "cls": "sm",
                    "lines": [DOL + K("pip install") + " releasetrain-inventory",
                              DOL + K("releasetrain-inventory") + " "
                              + S("--filter") + " python"]},
                   {"label": "Real output", "rv": 4, "cls": "sm",
                    "lines": [
                        O("NAME                    VERSION     PUBLISHER"),
                        O("----------------------  ----------  --------------------------"),
                        "Python 3.12.0 (64-bit)  3.12.150.0  Python Software Foundation",
                        "Python Launcher         3.12.150.0  Python Software Foundation"]}]},

        {"title": "Shape the output",
         "left": [("Filter, sort, limit", 2),
                  ("Table or JSON", 3),
                  ("Add the OS and dev tools", 4)],
         "right": [{"label": "Flags", "rv": 2, "cls": "sm",
                    "lines": [S("--filter") + " TEXT      " + C("# name contains TEXT"),
                              S("--sort") + " name|version|publisher",
                              S("--limit") + " N         " + C("# first N rows"),
                              S("--format") + " table|json|cyclonedx|spdx",
                              S("--dev-tools") + "      " + C("# node, git, docker, ..."),
                              S("--no-os") + "          " + C("# drop the OS entry")]}]},

        {"title": "An <span class='accent'>SBOM</span>, not just a list",
         "left": [("CycloneDX 1.6 or SPDX 2.3", 2),
                  ("Feeds scanners and audits", 2),
                  ("Machine labelled, not leaked", 3)],
         "wide": True,
         "right": [{"label": "Terminal", "rv": 3, "cls": "sm",
                    "lines": [DOL + K("releasetrain-inventory") + " "
                              + S("--format") + " cyclonedx "
                              + S("--machine") + " demo-host"]},
                   {"label": "Real output (trimmed)", "rv": 4, "cls": "sm",
                    "lines": [P("{"),
                              '  ' + O('"bomFormat"') + P(": ") + S('"CycloneDX"') + P(","),
                              '  ' + O('"specVersion"') + P(": ") + S('"1.6"') + P(","),
                              '  ' + O('"components"') + P(": [{"),
                              '    ' + O('"type"') + P(": ") + S('"application"') + P(","),
                              '    ' + O('"name"') + P(": ") + S('"Python 3.12.0 (64-bit)"') + P(","),
                              '    ' + O('"version"') + P(": ") + S('"3.12.150.0"'),
                              P("  }]}")]}]},

        {"title": "Send it to releasetrain",
         "left": [("Upload the scan to an account", 2),
                  ("Dry run shows what would go", 3),
                  ("Label each machine you scan", 4)],
         "wide": True,
         "right": [{"label": "Terminal", "rv": 3, "cls": "sm",
                    "lines": [DOL + K("releasetrain-inventory") + " " + S("--upload") + " \\",
                              "    " + S("--email") + " you@example.com \\",
                              "    " + S("--token") + " $RT_TOKEN \\",
                              "    " + S("--machine") + " lab-desktop " + H("--dry-run")]}]},

        {"kind": "close", "title": "Try it",
         "rows": ["<span class='accent'>pip install releasetrain-inventory</span>",
                  "pypi.org/project/releasetrain-inventory",
                  "github.com/SE4CPS/releasetrain-inventory"]},
    ],
    "narr": [
        "releasetrain-inventory answers one question about the machine in "
        "front of you: what software is actually installed, and at which "
        "version. It is a standard-library-only Python package, so there is "
        "nothing to configure, and it prints either a table you can read or "
        "an SBOM a scanner can read.",

        "That is harder than it sounds. A patch plan needs an inventory, but "
        "pip and npm only see libraries, not the applications around them. On "
        "Windows that list lives in the registry, on macOS in the Applications "
        "folder, on Linux in desktop launchers and the package manager. This "
        "reads all of them and gives you one answer.",

        "Installing is a single pip command, and running it is a single word. "
        "Here I filter to python so the demo stays small. You get the name, "
        "the version, the publisher, and where the entry was found. No "
        "arguments at all scans everything on the machine, including the "
        "operating system itself as its own entry.",

        "The same scan reshapes without any scripting of your own. Filter by "
        "name, sort, limit the rows, or switch the format to JSON. Two flags "
        "stay off by default because they execute binaries: dev-tools, which "
        "asks node, git and docker for their versions, and the Linux package "
        "listing.",

        "Ask for CycloneDX or SPDX and the same scan becomes a real software "
        "bill of materials, the format vulnerability scanners and audits "
        "already consume. Notice the machine flag: you choose the label that "
        "identifies the host in the document, so a shared report never has to "
        "carry the real hostname.",

        "Finally, the scan can go straight to a releasetrain account instead "
        "of your terminal, so a fleet of machines reports into one place. Pair "
        "the first upload with dry run, highlighted here: it prints exactly "
        "what would be sent, and sends nothing.",

        "That is releasetrain-inventory: one command from nothing to a "
        "versioned, auditable list of what is on the machine. Install it from "
        "PyPI, and the source and issue tracker are on GitHub under the "
        "SE4CPS organization.",
    ],
}


# --------------------------------------------------------------- 2 ----
sentiment = {
    "key": "releasetrain-sentiment",
    "name": "releasetrain-sentiment",
    "version": "0.2.1",
    "pypi": "https://pypi.org/project/releasetrain-sentiment/",
    "github": "https://github.com/SE4CPS/releasetrain-sentiment",
    "foot": "releasetrain &middot; pypi.org/project/releasetrain-sentiment "
            "&middot; github.com/SE4CPS/releasetrain-sentiment",
    "title": "releasetrain-sentiment: does the maintainer sound like the users?",
    "slides": [
        {"kind": "title",
         "eyebrow": "Python package &middot; pip install releasetrain-sentiment",
         "title": "releasetrain-<span class='accent'>sentiment</span>",
         "pills": ["VADER scoring", "author vs. community", "library + CLI"],
         "sub": "Measuring sentiment divergence in update threads."},

        {"title": "The problem: <span class='accent'>one average hides it</span>",
         "left": [("A thread is not one voice", 2),
                  ("The maintainer replies in it too", 2),
                  ("Average both and they cancel", 3),
                  ("Score each comment separately", 4)],
         "right": [{"label": "The question", "rv": 3,
                    "lines": [C("# a release thread"),
                              "",
                              "  maintainer: " + S('"fix coming soon"'),
                              "  user:       " + S('"same here, annoying"'),
                              "  maintainer: " + S('"thanks for the heads up"'),
                              "",
                              C("# calm author, unhappy community"),
                              C("# one mean score says: neutral")]}]},

        {"title": "The input: a thread",
         "left": [("Title, description, comments", 2),
                  ("is_author marks the maintainer", 3),
                  ("Plain JSON, no scraper needed", 4)],
         "wide": True,
         "right": [{"label": "thread.json", "rv": 2, "cls": "sm",
                    "lines": [P("{") + O('"title"') + P(": ") + S('"Update broke my build"') + P(","),
                              " " + O('"description"') + P(": ") + S('"Nothing compiles since 3.2.0"') + P(","),
                              " " + O('"comments"') + P(": ["),
                              "   " + P("{") + O('"text"') + P(": ") + S('"Known issue, fix coming soon"') + P(",")
                              + " " + H('"is_author": true') + P("},"),
                              "   " + P("{") + O('"text"') + P(": ") + S('"Same here, very annoying"') + P(",")
                              + " " + H('"is_author": false') + P("},"),
                              "   " + P("{") + O('"text"') + P(": ") + S('"Thanks for the heads up"') + P(",")
                              + " " + H('"is_author": true') + P("}"),
                              P(" ]}")]}]},

        {"title": "Score it from the terminal",
         "left": [("One subcommand per function", 2),
                  ("Reads a file or stdin", 2),
                  ("Every comment keeps its own score", 3)],
         "wide": True,
         "right": [{"label": "Terminal", "rv": 3, "cls": "sm",
                    "lines": [DOL + K("pip install") + " releasetrain-sentiment",
                              DOL + K("releasetrain-sentiment") + " score "
                              + S("--input") + " thread.json " + S("--pretty")]},
                   {"label": "Real output (trimmed)", "rv": 4, "cls": "sm",
                    "lines": [' ' + O('"text"') + P(": ") + S('"Same here, very annoying"') + P(","),
                              ' ' + O('"is_author"') + P(": ") + K("false") + P(","),
                              ' ' + O('"compound"') + P(": ") + N("-0.4576") + P(","),
                              ' ' + O('"label"') + P(": ") + S('"Negative"'),
                              "",
                              ' ' + O('"text"') + P(": ") + S('"Thanks for the heads up"') + P(","),
                              ' ' + O('"is_author"') + P(": ") + K("true") + P(","),
                              ' ' + O('"compound"') + P(": ") + N("0.4404") + P(","),
                              ' ' + O('"label"') + P(": ") + S('"Positive"')]}]},

        {"title": "The finding: <span class='accent'>divergence</span>",
         "left": [("Author average vs. community", 2),
                  ("Shift tracks it over time", 3),
                  ("Same thread, opposite signs", 4)],
         "wide": True,
         "right": [{"label": "Real output: trajectory", "rv": 3, "cls": "sm",
                    "lines": [P("{"),
                              '  ' + O('"author_avg"') + P(":    ") + H("0.2202") + P(","),
                              '  ' + O('"community_avg"') + P(": ") + H("-0.4576") + P(","),
                              '  ' + O('"author_shift"') + P(":    ") + N("0.0") + P(","),
                              '  ' + O('"community_shift"') + P(": ") + N("0.0"),
                              P("}")]},
                   {"label": "Reading it", "rv": 4, "cls": "sm",
                    "lines": [C("# author positive, community negative"),
                              C("# the gap is the signal")]}]},

        {"title": "Also a Python library",
         "left": [("Same functions the CLI calls", 2),
                  ("score_posts for a batch", 3),
                  ("Extras for classify and fetch", 4)],
         "wide": True,
         "right": [{"label": "Python", "rv": 2, "cls": "sm",
                    "lines": [K("from") + " releasetrain_sentiment " + K("import") + " \\",
                              "    score_post, trajectory_summary",
                              "",
                              "results " + P("=") + " " + K("score_post") + P("(post)"),
                              "summary " + P("=") + " " + K("trajectory_summary") + P("(results)")]},
                   {"label": "Optional extras", "rv": 4, "cls": "sm",
                    "lines": [DOL + K("pip install") + " " + S('"releasetrain-sentiment[classify]"'),
                              DOL + K("pip install") + " " + S('"releasetrain-sentiment[fetch]"')]}]},

        {"kind": "close", "title": "Try it",
         "rows": ["<span class='accent'>pip install releasetrain-sentiment</span>",
                  "pypi.org/project/releasetrain-sentiment",
                  "github.com/SE4CPS/releasetrain-sentiment"]},
    ],
    "narr": [
        "releasetrain-sentiment looks at a software update discussion and "
        "asks a sharper question than how do people feel. It asks whether the "
        "maintainer and the community feel the same way, by scoring every "
        "comment on its own and keeping track of who wrote it.",

        "Here is why that matters. A release thread is not one voice. The "
        "maintainer is in there replying, sounding calm and reassuring, while "
        "the users around them are frustrated. Average the whole thread "
        "together and those two cancel out into a neutral score that tells "
        "you nothing. So this package never averages them together.",

        "The input is plain JSON: a title, a description, and a list of "
        "comments. The one field that does the real work is is underscore "
        "author, the boolean marking which comments came from the maintainer. "
        "You bring the thread however you like, so no scraper and no API "
        "credentials are built into the tool.",

        "Scoring it is one command. Every comment comes back with its own "
        "compound score from minus one to plus one, a label, and the author "
        "flag carried through. Look at these two from the same thread: the "
        "user is negative, at minus zero point four six; the maintainer "
        "positive, at plus zero point four four.",

        "Roll those up and you get the trajectory, the actual finding. Author "
        "average, positive zero point two two. Community average, negative "
        "zero point four six. Same thread, opposite signs. The two shift "
        "values track that gap as the discussion moves, so you can watch "
        "divergence grow or close.",

        "Everything the command line does, the library does: each subcommand "
        "is a thin wrapper over the same function, so the two cannot drift "
        "apart. Score one post or a batch. Two optional extras add a trained "
        "classifier and a live API fetcher, kept out of the base install.",

        "That is releasetrain-sentiment: per-comment scoring that keeps the "
        "maintainer and the community apart, so divergence is visible instead "
        "of averaged away. It is on PyPI, and the source is on GitHub under "
        "the SE4CPS organization.",
    ],
}


# --------------------------------------------------------------- 3 ----
triage = {
    "key": "releasetrain-triage-bench",
    "name": "releasetrain-triage-bench",
    "version": "0.1.0",
    "pypi": "https://pypi.org/project/releasetrain-triage-bench/",
    "github": "https://github.com/SE4CPS/releasetrain-triage-bench",
    "foot": "releasetrain &middot; pypi.org/project/releasetrain-triage-bench "
            "&middot; github.com/SE4CPS/releasetrain-triage-bench",
    "title": "releasetrain-triage-bench: scoring an AI agent without punishing its judgment",
    "slides": [
        {"kind": "title",
         "eyebrow": "Python package &middot; pip install releasetrain-triage-bench",
         "title": "releasetrain-<span class='accent'>triage-bench</span>",
         "pills": ["guardrail compliance", "pairwise constraints", "runs offline"],
         "sub": "A reproducible benchmark for agentic update triage."},

        {"title": "The problem: <span class='accent'>no one true order</span>",
         "left": [("An agent ranks what to patch first", 2),
                  ("Grade it against one fixed list", 3),
                  ("...and you punish judgment", 3),
                  ("So do not grade the whole order", 4)],
         "right": [{"label": "The trap", "rv": 3,
                    "lines": [C("# hardcoded answer key"),
                              "  1. OpenSSL",
                              "  2. Kubernetes",
                              "  3. curl",
                              "",
                              C("# agent swaps 2 and 3 for a"),
                              C("# defensible reason  ->  marked wrong")]}]},

        {"title": "The idea: <span class='accent'>partial</span> constraints",
         "left": [("A guardrail is a pairwise rule", 2),
                  ("Built from verifiable facts", 3),
                  ("Silent where it has no opinion", 4)],
         "wide": True,
         "right": [{"label": "One real constraint", "rv": 3, "cls": "sm",
                    "lines": [' ' + O('"guardrail_id"') + P(": ") + S('"security_cve_cvss_ordering"') + P(","),
                              ' ' + O('"component_a"') + P(": ") + S('"OpenSSL"') + P(","),
                              ' ' + O('"component_b"') + P(": ") + S('"curl"') + P(","),
                              ' ' + O('"reason"') + P(": ") + S('"OpenSSL has a known CVE'),
                              S('             (CVE-2024-TEST-1); curl has none."')]},
                   {"label": "Facts it draws on", "rv": 4, "cls": "sm",
                    "lines": [C("# NIST NVD CVSS scores"),
                              C("# version bump size"),
                              C("# component criticality")]}]},

        {"title": "Run it: no server, no key",
         "left": [("Bundled sample benchmark", 2),
                  ("Dependency-free baseline system", 2),
                  ("One command, offline", 3)],
         "wide": True,
         "right": [{"label": "Terminal", "rv": 3, "cls": "sm",
                    "lines": [DOL + K("pip install") + " releasetrain-triage-bench",
                              DOL + K("releasetrain-triage-bench") + " evaluate"]},
                   {"label": "Real output (trimmed)", "rv": 4, "cls": "sm",
                    "lines": [' ' + O('"scenario_id"') + P(": ") + S('"security_cve_vs_none"') + P(","),
                              ' ' + O('"mode"') + P(": ") + S('"security"') + P(","),
                              ' ' + O('"output"') + P(": [{") + O('"component"') + P(": ")
                              + S('"OpenSSL"') + P(", ") + O('"order"') + P(": ") + N("1") + P("},"),
                              '            ' + P("{") + O('"component"') + P(": ")
                              + S('"curl"') + P(", ") + O('"order"') + P(": ") + N("2") + P("}],"),
                              ' ' + O('"violations"') + P(": []") + P(",") + " " + O('"attempts"')
                              + P(": ") + N("1")]}]},

        {"title": "The score: <span class='accent'>violation rate</span>",
         "left": [("Of every constraint, how many broke", 2),
                  ("Per mode and per guardrail", 3),
                  ("One guardrail failing is visible", 4)],
         "wide": True,
         "right": [{"label": "Real output: summary", "rv": 3, "cls": "sm",
                    "lines": [' ' + O('"violation_rate"') + P(": {"),
                              '   ' + O('"security"') + P(": ") + N("0.2") + P(", ")
                              + O('"stability"') + P(": ") + N("0.333") + P(", ")
                              + O('"both"') + P(": ") + N("0.143") + P("},"),
                              ' ' + O('"violation_rate_by_guardrail"') + P(": {"),
                              '   ' + O('"security_cve_cvss_ordering"') + P(": ") + N("0.0") + P(","),
                              '   ' + O('"stability_bump_risk_ordering"') + P(": ") + N("0.0") + P(","),
                              '   ' + O('"community_risk_citation"') + P(": ") + H("1.0") + P("},"),
                              ' ' + O('"total_constraints"') + P(": ") + N("15") + P(", ")
                              + O('"total_violations"') + P(": ") + N("3")]}]},

        {"title": "Bench your own system",
         "left": [("One method, no base class", 2),
                  ("Or point it at an HTTP endpoint", 3),
                  ("Dynamic mode lets it self-correct", 4)],
         "wide": True,
         "right": [{"label": "Python", "rv": 2, "cls": "sm",
                    "lines": [K("class") + " MyTriageSystem" + P(":"),
                              "    " + K("def") + " triage" + P("(") + "self, components, mode, feedback"
                              + P("=") + K("None") + P("):"),
                              "        " + C("# return ranked components"),
                              ""]},
                   {"label": "Terminal", "rv": 3, "cls": "sm",
                    "lines": [DOL + K("releasetrain-triage-bench") + " evaluate \\",
                              "    " + S("--system") + " http " + S("--endpoint") + " $URL " + H("--dynamic")]}]},

        {"kind": "close", "title": "Try it",
         "rows": ["<span class='accent'>pip install releasetrain-triage-bench</span>",
                  "pypi.org/project/releasetrain-triage-bench",
                  "github.com/SE4CPS/releasetrain-triage-bench"]},
    ],
    "narr": [
        "releasetrain-triage-bench is a benchmark for agentic systems that "
        "decide which software update to patch first. It measures one thing "
        "on purpose: guardrail compliance. Not whether the ranking is "
        "objectively right, which nobody can define, but whether the system "
        "respected the rules it was built with.",

        "Here is the trap it avoids. If you grade an agent against one "
        "hardcoded answer key, then the moment it swaps two items for a "
        "perfectly defensible reason, you mark it wrong. You have punished it "
        "for exercising the judgment you delegated to it in the first place. "
        "So this harness never grades the whole ordering.",

        "Instead a guardrail states one pairwise constraint it is actually "
        "confident about. Here is a real one from the bundled benchmark: "
        "OpenSSL must not rank below curl, because OpenSSL has a known CVE and "
        "curl has none. The facts come from NVD severity scores, bump size and "
        "a criticality taxonomy. Where a guardrail has no opinion, the system "
        "is free.",

        "Running it takes no setup at all. Install, then evaluate. The sample "
        "benchmark and a deterministic baseline system both ship inside the "
        "package, so there is no server, no API key and no network call. Each "
        "run reports the scenario, the mode, the ranking the system produced, "
        "and the violations found in it.",

        "The headline number is the violation rate: of every constraint the "
        "guardrails derived, what fraction did the output contradict. You get "
        "it per mode and per guardrail, and that breakdown is the useful part. "
        "Here two guardrails sit at zero while community risk citation is at "
        "one point zero, failing every time. An aggregate would have hidden "
        "that.",

        "To bench your own system you implement one method called triage. "
        "There is no base class to inherit. Or skip Python entirely and point "
        "the harness at an HTTP endpoint. Dynamic mode, highlighted here, "
        "feeds violations back and lets the system correct itself within a "
        "bounded number of attempts, which is a fairer test of an agent.",

        "That is releasetrain-triage-bench: a reproducible way to ask whether "
        "an agent respected its guardrails, without pretending there is one "
        "correct ranking. It is on PyPI, and the source is on GitHub under "
        "the SE4CPS organization.",
    ],
}


# --------------------------------------------------------------- 4 ----
ask = {
    "key": "shell-ask",
    "name": "shell-ask / se4cps-ask",
    "version": "0.2.1",
    "pypi": "https://pypi.org/project/shell-ask/",
    "github": "https://pypi.org/project/se4cps-ask/",
    "foot": "pypi.org/project/shell-ask &middot; also published as se4cps-ask "
            "&middot; COMP-175, University of the Pacific",
    "title": "shell-ask: plain English in, Linux command out, with a local model",
    "slides": [
        {"kind": "title",
         "eyebrow": "Python package &middot; pip install shell-ask",
         "title": "shell-<span class='accent'>ask</span>",
         "pills": ["local via Ollama", "confirm before running", "explains the output"],
         "sub": "Plain English in, Linux command out."},

        {"title": "The problem: <span class='accent'>you know the goal</span>",
         "left": [("You know what you want", 2),
                  ("You do not recall the flags", 2),
                  ("So you leave the terminal", 3),
                  ("...and paste back something risky", 4)],
         "right": [{"label": "The gap", "rv": 3,
                    "lines": [C("# what you want"),
                              "  " + S('"count the json files here"'),
                              "",
                              C("# what the shell wants"),
                              "  find . -type f -name " + S("'*.json'") + " | wc -l",
                              "",
                              C("# ask closes that gap, in place")]}]},

        {"title": "Ask in plain English",
         "left": [("Installs an ask command", 2),
                  ("Quote the request, that is all", 2),
                  ("Defaults to a local model", 3)],
         "wide": True,
         "right": [{"label": "Terminal", "rv": 3, "cls": "sm",
                    "lines": [DOL + K("pip install") + " shell-ask",
                              DOL + K("ask") + " " + S('"count the number of json files in this directory"')]},
                   {"label": "Real output", "rv": 4, "cls": "sm",
                    "lines": [P("(using Ollama (local), model: llama3.2:3b)"),
                              "",
                              H("find . -type f -name '*.json' | wc -l"),
                              C("# counts the number of files with a .json"),
                              C("# extension in the current directory")]}]},

        {"title": "It asks before it acts",
         "left": [("Nothing runs unprompted", 2),
                  ("Default answer is no", 3),
                  ("You read it first, then decide", 4)],
         "wide": True,
         "right": [{"label": "Real output", "rv": 3, "cls": "sm",
                    "lines": ["find . -type f -name " + S("'*.json'") + " | wc -l",
                              C("# counts the number of files with a .json extension"),
                              "",
                              "Run it? " + H("[y/N]")]},
                   {"label": "Why it matters", "rv": 4, "cls": "sm",
                    "lines": [C("# a generated command is a proposal,"),
                              C("# not an instruction")]}]},

        {"title": "Then it reads the output back",
         "left": [("Runs the command you approved", 2),
                  ("Explains what came back", 3),
                  ("Answer, not just a number", 4)],
         "wide": True,
         "right": [{"label": "Real output", "rv": 3, "cls": "sm",
                    "lines": [DOL + "find . -type f -name " + S("'*.json'") + " | wc -l",
                              H("4")]},
                   {"label": "Real output: interpretation", "rv": 4, "cls": "sm",
                    "lines": ['This command found and counted the number of',
                              'JSON files in the current directory and its',
                              'subdirectories. The output ' + S('"4"') + ' means there',
                              'are 4 JSON files in the directory hierarchy.']}]},

        {"title": "Local by default, remote on request",
         "left": [("Ollama needs no key at all", 2),
                  ("Swap provider with one flag", 3),
                  ("Built for COMP-175, Module 15", 4)],
         "wide": True,
         "right": [{"label": "Real output: --list-providers", "rv": 3, "cls": "sm",
                    "lines": [H("ollama") + "     Ollama (local)   llama3.2:3b  " + C("(no key)"),
                              "groq       Groq (remote)    llama-3.1-8b-instant",
                              "openai     OpenAI (remote)  gpt-4o-mini",
                              "anthropic  Anthropic        claude-haiku-5-5"]},
                   {"label": "Terminal", "rv": 4, "cls": "sm",
                    "lines": [DOL + K("ask") + " " + S("-p") + " groq " + S('"show listening ports"')]}]},

        {"kind": "close", "title": "Try it",
         "rows": ["<span class='accent'>pip install shell-ask</span>",
                  "pypi.org/project/shell-ask",
                  "also published as se4cps-ask"]},
    ],
    "narr": [
        "shell-ask turns a sentence into a shell command, shows it to you, "
        "and only runs it if you say yes. It is the Python packaging of the "
        "ask script used in COMP-175, System Administration and Security, and "
        "by default it runs entirely on a local model, so nothing you type "
        "leaves the machine.",

        "The problem it solves is small and constant. You know what you want. "
        "You do not remember the flags. So you leave the terminal, search, and "
        "paste back something you have not fully read. That last step is where "
        "the risk lives, and this keeps the loop inside the shell.",

        "Install it and you get an ask command. Quote your request in plain "
        "English and that is the entire interface. It tells you which "
        "provider and model it used, then prints the command it came up with, "
        "with a comment line explaining what the command actually does.",

        "Now the important part. It does not run anything yet. It asks, and "
        "the default answer is capital N: press enter and nothing happens. "
        "You get to read the command before it touches your machine. A "
        "generated command is a proposal, not an instruction, and that "
        "distinction is the whole safety design of this tool.",

        "Say yes and it runs the command you just read, then interprets what "
        "came back. Here the output is the single character four, and the "
        "explanation turns that into an actual answer: there are four JSON "
        "files in this directory and its subdirectories. You get the result "
        "and the reading of it together.",

        "By default it talks to Ollama on your own machine, which needs no "
        "API key and sends nothing out. One flag switches to Groq, OpenAI, or "
        "Anthropic when you want a larger model and have a key for it. The "
        "same package is on PyPI twice, as shell-ask and as se4cps-ask.",

        "That is shell-ask: plain English in, a command you can read out, "
        "confirmation before anything runs, and an explanation of what came "
        "back. Install it from PyPI as shell-ask, or as se4cps-ask.",
    ],
}


PKGS = [inventory, sentiment, triage, ask]
