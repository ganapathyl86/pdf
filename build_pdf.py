"""
Pure-Python PDF generator (no external dependencies).
Builds a professional PDF with multiple pages, sections, and embedded
clickable YouTube hyperlinks via PDF /Link annotations.
"""

import os
import zlib
from datetime import date

# ---------------------------------------------------------------------------
# Page geometry (A4)
# ---------------------------------------------------------------------------
PAGE_W = 595.276          # A4 width  in points
PAGE_H = 841.890          # A4 height in points
MARGIN_L = 56
MARGIN_R = 56
MARGIN_T = 64
MARGIN_B = 60
CONTENT_W = PAGE_W - MARGIN_L - MARGIN_R

# Brand colors (RGB 0-1)
COLOR_PRIMARY    = (0.10, 0.18, 0.40)   # deep navy
COLOR_ACCENT     = (0.86, 0.13, 0.16)   # YouTube red
COLOR_LINK       = (0.04, 0.32, 0.71)   # link blue
COLOR_MUTED      = (0.40, 0.42, 0.48)
COLOR_RULE       = (0.82, 0.84, 0.88)
COLOR_BG_CARD    = (0.96, 0.97, 0.99)
COLOR_TEXT       = (0.13, 0.15, 0.20)
COLOR_WHITE      = (1.00, 1.00, 1.00)

# ---------------------------------------------------------------------------
# Helvetica character widths (AFM, units of 1/1000 em).
# Subset is enough for ASCII; missing chars default to 500.
# ---------------------------------------------------------------------------
HELV_WIDTHS = {
    ' ': 278, '!': 278, '"': 355, '#': 556, '$': 556, '%': 889, '&': 667,
    "'": 191, '(': 333, ')': 333, '*': 389, '+': 584, ',': 278, '-': 333,
    '.': 278, '/': 278, '0': 556, '1': 556, '2': 556, '3': 556, '4': 556,
    '5': 556, '6': 556, '7': 556, '8': 556, '9': 556, ':': 278, ';': 278,
    '<': 584, '=': 584, '>': 584, '?': 556, '@': 1015, 'A': 667, 'B': 667,
    'C': 722, 'D': 722, 'E': 667, 'F': 611, 'G': 778, 'H': 722, 'I': 278,
    'J': 500, 'K': 667, 'L': 556, 'M': 833, 'N': 722, 'O': 778, 'P': 667,
    'Q': 778, 'R': 722, 'S': 667, 'T': 611, 'U': 722, 'V': 667, 'W': 944,
    'X': 667, 'Y': 667, 'Z': 611, '[': 278, '\\': 278, ']': 278, '^': 469,
    '_': 556, '`': 333, 'a': 556, 'b': 556, 'c': 500, 'd': 556, 'e': 556,
    'f': 278, 'g': 556, 'h': 556, 'i': 222, 'j': 222, 'k': 500, 'l': 222,
    'm': 833, 'n': 556, 'o': 556, 'p': 556, 'q': 556, 'r': 333, 's': 500,
    't': 278, 'u': 556, 'v': 500, 'w': 722, 'x': 500, 'y': 500, 'z': 500,
    '{': 334, '|': 260, '}': 334, '~': 584,
}
HELVB_WIDTHS = {
    ' ': 278, '!': 333, '"': 474, '#': 556, '$': 556, '%': 889, '&': 722,
    "'": 238, '(': 333, ')': 333, '*': 389, '+': 584, ',': 278, '-': 333,
    '.': 278, '/': 278, '0': 556, '1': 556, '2': 556, '3': 556, '4': 556,
    '5': 556, '6': 556, '7': 556, '8': 556, '9': 556, ':': 333, ';': 333,
    '<': 584, '=': 584, '>': 584, '?': 611, '@': 975, 'A': 722, 'B': 722,
    'C': 722, 'D': 722, 'E': 667, 'F': 611, 'G': 778, 'H': 722, 'I': 278,
    'J': 556, 'K': 722, 'L': 611, 'M': 833, 'N': 722, 'O': 778, 'P': 667,
    'Q': 778, 'R': 722, 'S': 667, 'T': 611, 'U': 722, 'V': 667, 'W': 944,
    'X': 667, 'Y': 667, 'Z': 611, '[': 333, '\\': 278, ']': 333, '^': 584,
    '_': 556, '`': 333, 'a': 556, 'b': 611, 'c': 556, 'd': 611, 'e': 556,
    'f': 333, 'g': 611, 'h': 611, 'i': 278, 'j': 278, 'k': 556, 'l': 278,
    'm': 889, 'n': 611, 'o': 611, 'p': 611, 'q': 611, 'r': 389, 's': 556,
    't': 333, 'u': 611, 'v': 556, 'w': 778, 'x': 556, 'y': 556, 'z': 500,
    '{': 389, '|': 280, '}': 389, '~': 584,
}


def _ascii(text):
    """Best-effort ASCII fallback so PDF WinAnsi works."""
    repl = {
        '\u2013': '-', '\u2014': '-', '\u2018': "'", '\u2019': "'",
        '\u201c': '"', '\u201d': '"', '\u2026': '...', '\u2122': '(TM)',
        '\u00a0': ' ', '\u2022': '*', '\u00ae': '(R)', '\u00a9': '(c)',
        '\u00bd': '1/2', '\u00d7': 'x',
    }
    for k, v in repl.items():
        text = text.replace(k, v)
    return text.encode('ascii', 'replace').decode('ascii')


def text_width(text, size, bold=False):
    table = HELVB_WIDTHS if bold else HELV_WIDTHS
    return sum(table.get(c, 500) for c in text) * size / 1000.0


def wrap_text(text, max_w, size, bold=False):
    """Greedy word-wrap; long words get hard-broken."""
    text = _ascii(text)
    lines = []
    for paragraph in text.split('\n'):
        words = paragraph.split(' ')
        current = ''
        for word in words:
            # Hard-break very long words.
            while text_width(word, size, bold) > max_w:
                # find largest prefix that fits
                for i in range(len(word), 0, -1):
                    if text_width(word[:i], size, bold) <= max_w:
                        if current:
                            lines.append(current)
                            current = ''
                        lines.append(word[:i])
                        word = word[i:]
                        break
                else:
                    break
            test = (current + ' ' + word) if current else word
            if text_width(test, size, bold) <= max_w:
                current = test
            else:
                if current:
                    lines.append(current)
                current = word
        lines.append(current)
    return lines


def pdf_escape(text):
    """Escape text for a PDF (...) literal."""
    return (text.replace('\\', '\\\\')
                .replace('(',  '\\(')
                .replace(')',  '\\)'))


# ---------------------------------------------------------------------------
# A tiny page builder: collects draw operations and link annotation rects,
# then converts to a content stream + /Annots array on emit.
# ---------------------------------------------------------------------------
class Page:
    def __init__(self):
        self.ops = []           # content stream pieces
        self.links = []         # list of (rect, uri)

    # primitive draw ops --------------------------------------------------
    def rect_fill(self, x, y, w, h, color):
        r, g, b = color
        self.ops.append('%.3f %.3f %.3f rg' % (r, g, b))
        self.ops.append('%.2f %.2f %.2f %.2f re f' % (x, y, w, h))

    def rect_stroke(self, x, y, w, h, color, lw=0.5):
        r, g, b = color
        self.ops.append('%.3f %.3f %.3f RG' % (r, g, b))
        self.ops.append('%.2f w' % lw)
        self.ops.append('%.2f %.2f %.2f %.2f re S' % (x, y, w, h))

    def line(self, x1, y1, x2, y2, color, lw=0.5):
        r, g, b = color
        self.ops.append('%.3f %.3f %.3f RG' % (r, g, b))
        self.ops.append('%.2f w' % lw)
        self.ops.append('%.2f %.2f m %.2f %.2f l S' % (x1, y1, x2, y2))

    def text(self, x, y, txt, size=10, bold=False, color=COLOR_TEXT):
        font = '/F2' if bold else '/F1'
        r, g, b = color
        self.ops.append('BT')
        self.ops.append('%.3f %.3f %.3f rg' % (r, g, b))
        self.ops.append('%s %.2f Tf' % (font, size))
        self.ops.append('%.2f %.2f Td' % (x, y))
        self.ops.append('(%s) Tj' % pdf_escape(_ascii(txt)))
        self.ops.append('ET')

    def link(self, x, y, w, h, uri):
        # PDF link rect is [x1 y1 x2 y2] in user-space, y from bottom.
        self.links.append(((x, y, x + w, y + h), uri))

    # high-level helpers --------------------------------------------------
    def heading_band(self, title, subtitle=None):
        self.rect_fill(0, PAGE_H - 56, PAGE_W, 56, COLOR_PRIMARY)
        self.text(MARGIN_L, PAGE_H - 36, title,
                  size=18, bold=True, color=COLOR_WHITE)
        if subtitle:
            self.text(MARGIN_L, PAGE_H - 51, subtitle,
                      size=9, color=(0.85, 0.88, 0.95))

    def page_footer(self, page_num, total):
        self.line(MARGIN_L, MARGIN_B - 20,
                  PAGE_W - MARGIN_R, MARGIN_B - 20,
                  COLOR_RULE, lw=0.4)
        self.text(MARGIN_L, MARGIN_B - 35,
                  'AI / Coding Learning Path - Curated YouTube Playlist',
                  size=8, color=COLOR_MUTED)
        right = 'Page %d of %d' % (page_num, total)
        w = text_width(right, 8)
        self.text(PAGE_W - MARGIN_R - w, MARGIN_B - 35,
                  right, size=8, color=COLOR_MUTED)


# ---------------------------------------------------------------------------
# PDF document writer
# ---------------------------------------------------------------------------
class PDF:
    def __init__(self):
        self.objects = []   # bytes-encoded body of each indirect object
        self.pages_obj_id = None
        self.font_obj_ids = {}

    def _new_obj(self, body):
        self.objects.append(body)
        return len(self.objects)   # 1-indexed

    def add_font(self, name, base_font):
        body = ('<< /Type /Font /Subtype /Type1 /BaseFont /%s '
                '/Encoding /WinAnsiEncoding >>' % base_font).encode()
        oid = self._new_obj(body)
        self.font_obj_ids[name] = oid
        return oid

    def add_pages_placeholder(self):
        # Reserve object id 1 for catalog, 2 for pages -> we'll set them later.
        self.objects.append(b'')   # catalog placeholder
        self.objects.append(b'')   # pages placeholder
        return 1, 2

    def emit_page(self, page, page_id_alloc):
        # 1. content stream (compressed)
        stream_data = '\n'.join(page.ops).encode('latin-1')
        compressed = zlib.compress(stream_data)
        content_body = (b'<< /Length %d /Filter /FlateDecode >>\n'
                        b'stream\n' % len(compressed)
                        + compressed + b'\nendstream')
        content_id = self._new_obj(content_body)

        # 2. annotation objects for each link
        annot_ids = []
        for rect, uri in page.links:
            x1, y1, x2, y2 = rect
            annot_body = (
                '<< /Type /Annot /Subtype /Link '
                '/Rect [%.2f %.2f %.2f %.2f] '
                '/Border [0 0 0] '
                '/H /I '
                '/A << /Type /Action /S /URI /URI (%s) >> >>'
                % (x1, y1, x2, y2, pdf_escape(uri))
            ).encode('latin-1')
            annot_ids.append(self._new_obj(annot_body))

        annots = ''
        if annot_ids:
            annots = ' /Annots [%s]' % ' '.join('%d 0 R' % a for a in annot_ids)

        # 3. page object
        page_body = (
            '<< /Type /Page /Parent %d 0 R '
            '/MediaBox [0 0 %.3f %.3f] '
            '/Resources << /Font << /F1 %d 0 R /F2 %d 0 R >> >> '
            '/Contents %d 0 R%s >>' % (
                self.pages_obj_id, PAGE_W, PAGE_H,
                self.font_obj_ids['F1'], self.font_obj_ids['F2'],
                content_id, annots)
        ).encode('latin-1')
        return self._new_obj(page_body)

    def finalize(self, page_obj_ids, title, author):
        # Pages tree object
        kids = ' '.join('%d 0 R' % pid for pid in page_obj_ids)
        pages_body = ('<< /Type /Pages /Count %d /Kids [%s] >>'
                      % (len(page_obj_ids), kids)).encode('latin-1')
        self.objects[self.pages_obj_id - 1] = pages_body

        # Catalog object
        cat_body = ('<< /Type /Catalog /Pages %d 0 R >>'
                    % self.pages_obj_id).encode('latin-1')
        self.objects[0] = cat_body

        # Info dictionary
        info_body = (
            '<< /Title (%s) /Author (%s) /Producer (Kiro PurePyPDF) '
            '/CreationDate (D:%s) >>' % (
                pdf_escape(title), pdf_escape(author),
                date.today().strftime('%Y%m%d000000'))
        ).encode('latin-1')
        info_id = self._new_obj(info_body)

        # Build PDF file bytes
        out = bytearray()
        out += b'%PDF-1.7\n%\xE2\xE3\xCF\xD3\n'
        offsets = [0]   # offsets[0] is for object 0 (the free entry)
        for i, body in enumerate(self.objects, start=1):
            offsets.append(len(out))
            out += ('%d 0 obj\n' % i).encode('latin-1') + body + b'\nendobj\n'
        xref_pos = len(out)

        # xref
        n = len(self.objects) + 1
        out += ('xref\n0 %d\n' % n).encode('latin-1')
        out += b'0000000000 65535 f \n'
        for off in offsets[1:]:
            out += ('%010d 00000 n \n' % off).encode('latin-1')

        # trailer
        out += (
            'trailer\n<< /Size %d /Root 1 0 R /Info %d 0 R >>\n'
            'startxref\n%d\n%%%%EOF\n' % (n, info_id, xref_pos)
        ).encode('latin-1')

        return bytes(out)


# ---------------------------------------------------------------------------
# Curated content
# ---------------------------------------------------------------------------
def yt(vid, *, search=False):
    if search:
        from urllib.parse import quote
        return 'https://www.youtube.com/results?search_query=' + quote(vid)
    return 'https://www.youtube.com/watch?v=' + vid


SECTIONS = [
    {
        'title': '1. Claude Code for Beginners',
        'intro': ('Start here if you have never used Claude Code. These videos '
                  'cover what Claude Code is, installation on Mac/Windows/WSL, '
                  'first commands, and the plan-then-execute workflow that '
                  'makes the agent actually useful.'),
        'videos': [
            {
                'title': "Claude Code Beginner's Tutorial: Build a Movie App in 15 Minutes",
                'creator': 'Peter Yang',
                'duration': '~17 min',
                'why': ('A fast, hands-on first run: install in terminal and '
                        'in Cursor, clone an existing app, run it locally, '
                        'and have Claude add a feature.'),
                'url': yt('GepHGs_CZdk'),
            },
            {
                'title': 'Claude Code Clearly Explained (and how to use it)',
                'creator': 'AI Tutorial Channel',
                'duration': '~20 min',
                'why': ('A concept-first explainer aimed at non-coders who '
                        'want to ship a startup idea or first software '
                        'project with Claude Code.'),
                'url': yt('zxMjOqM7DFs'),
            },
            {
                'title': 'Claude Code Best Practices',
                'creator': 'Anthropic / community walkthrough',
                'duration': '~30 min',
                'why': ('Goes beyond hello-world: how Claude actually '
                        'navigates a codebase, when to interrupt it, and '
                        'how to keep sessions productive.'),
                'url': yt('gv0WHhKelSE'),
            },
        ],
    },
    {
        'title': '2. Alternatives to Claude Code',
        'intro': ('Claude Code is great, but you should know the field. These '
                  'videos compare Claude Code with Cursor, GitHub Copilot, '
                  'Cline, Aider, Gemini CLI/Antigravity and more so you can '
                  'pick the right tool per task.'),
        'videos': [
            {
                'title': 'Antigravity + Claude Code Is INSANE!',
                'creator': 'AI Coding review channel',
                'duration': '~12 min',
                'why': ('Hands-on demo combining Google\'s Antigravity for '
                        'backend scaffolding with Claude Code for frontend '
                        'polish on a real landing page build.'),
                'url': yt('tK2MOxGsB-o'),
            },
            {
                'title': 'How to Make Claude Code Better Every Time You Use It',
                'creator': 'Productivity creator',
                'duration': '~50 min',
                'why': ('Workflow tips that close the gap between Claude '
                        'Code and IDE-style competitors like Cursor.'),
                'url': yt('g6z_4TMDiaE'),
            },
            {
                'title': 'Cursor vs Claude Code vs Copilot vs Cline (search)',
                'creator': 'Multiple creators',
                'duration': 'varies',
                'why': ('Live YouTube search for the freshest 2025-2026 '
                        'comparisons - tools and pricing change quickly.'),
                'url': yt('Cursor vs Claude Code vs Copilot vs Cline 2025 comparison',
                          search=True),
            },
        ],
    },
    {
        'title': '3. What is Ollama',
        'intro': ('Ollama lets you run open-source LLMs (Llama, Qwen, Gemma, '
                  'DeepSeek, gpt-oss, etc.) on your own machine. These videos '
                  'explain the concept, install it on your OS, pull your '
                  'first model, and chat through CLI / REST API.'),
        'videos': [
            {
                'title': 'What is Ollama? (Beginner Explained, search)',
                'creator': 'Multiple creators',
                'duration': 'varies',
                'why': ('Multiple short explainers comparing Ollama to '
                        'cloud APIs and showing the very first install.'),
                'url': yt('what is Ollama explained beginners 2025', search=True),
            },
            {
                'title': 'Ollama Tutorial - Install, Run & Manage Local AI Models',
                'creator': 'Multiple creators',
                'duration': 'varies',
                'why': ('Step-by-step from "ollama run llama3" to using the '
                        'REST API and Open WebUI front-end.'),
                'url': yt('Ollama tutorial install local LLM 2025', search=True),
            },
            {
                'title': 'Run LLMs Locally with Ollama (Practical Demo)',
                'creator': 'Open-source AI channel',
                'duration': '~15 min',
                'why': ('Concrete demo of switching between models, using '
                        'quantization to fit small GPUs, and basic prompt '
                        'engineering.'),
                'url': yt('run LLM locally Ollama tutorial complete', search=True),
            },
        ],
    },
    {
        'title': '4. Run Claude Code Locally - Free Unlimited Usage',
        'intro': ('Since January 2026 Ollama supports the Anthropic Messages '
                  'API, so you can point Claude Code at a local model and pay '
                  '$0 in tokens. These videos cover the env-var setup, model '
                  'choice (Qwen3 / Gemma3 / DeepSeek), and known limits.'),
        'videos': [
            {
                'title': 'Run Claude Code Free with Ollama Local Models',
                'creator': 'Multiple creators',
                'duration': 'varies',
                'why': ('Search results: latest setup guides for the 2 env '
                        'variables that re-route Claude Code to Ollama.'),
                'url': yt('run Claude Code free Ollama local 2025', search=True),
            },
            {
                'title': 'Claude Code + Ollama on Phone / Low-spec PC for FREE',
                'creator': 'AbuZar Ansari & community',
                'duration': '~10 min',
                'why': ('Walkthrough using OpenRouter and Ollama as no-cost '
                        'backends, including hardware tips for laptops.'),
                'url': yt('Claude Code Ollama setup tutorial free unlimited',
                          search=True),
            },
            {
                'title': 'Local Free AI Coding Stack: Claude Code + Qwen + Ollama',
                'creator': 'AI engineering blogs / videos',
                'duration': 'varies',
                'why': ('Real benchmark of Qwen 3 Coder vs cloud Claude '
                        'inside Claude Code - what works, what does not.'),
                'url': yt('Claude Code Qwen Ollama local setup benchmark',
                          search=True),
            },
        ],
    },
    {
        'title': '5. Build Projects with Claude Code, Step by Step',
        'intro': ('From a 15-minute movie app to a multi-hour automation '
                  'course - these full builds show the prompt patterns, '
                  'planning style, and review steps that produce shippable '
                  'code instead of demoware.'),
        'videos': [
            {
                'title': "Build a Movie App in 15 Minutes with Claude Code",
                'creator': 'Peter Yang',
                'duration': '~17 min',
                'why': ('The original first-project tutorial - cloning, '
                        'running, and adding features end-to-end.'),
                'url': yt('GepHGs_CZdk'),
            },
            {
                'title': "Claude Code's Creator Does This Before Every Project",
                'creator': 'Anthropic engineering / interview',
                'duration': '~25 min',
                'why': ('The exact prep checklist (CLAUDE.md, scope, tests) '
                        'used internally by the team that built Claude Code.'),
                'url': yt('B-UXpneKw6M'),
            },
            {
                'title': 'Claude FULL COURSE 1 HOUR (Build & Automate Anything)',
                'creator': 'AI automation channel',
                'duration': '~60 min',
                'why': ('Connects Claude to GitHub, Drive, Gmail, Calendar, '
                        'Zapier and PayPal so you can ship real automations.'),
                'url': yt('KrKhfm2Xuho'),
            },
            {
                'title': 'How to Make Claude Code Better Every Time You Use It',
                'creator': 'Productivity creator',
                'duration': '~50 min',
                'why': ('Layered workflow patterns - sub-agents, scratchpads, '
                        'commit-per-step - that compound across projects.'),
                'url': yt('g6z_4TMDiaE'),
            },
        ],
    },
    {
        'title': '6. Build AI Agents with Claude Code - Zero to Hero',
        'intro': ('Move beyond chat: design tool-using agents, multi-agent '
                  'orchestration, persistent memory, and approvals. These '
                  'cover both the Claude Agent SDK and visual platforms '
                  'like n8n driven by Claude.'),
        'videos': [
            {
                'title': 'Full Course: AI Agents for Beginners (Lessons 1-10)',
                'creator': 'Microsoft (ai-agents-for-beginners)',
                'duration': 'multi-hour course',
                'why': ('Microsoft\'s open course with translations and code '
                        'samples - solid foundation regardless of your tool.'),
                'url': yt('OhI005_aJkA'),
            },
            {
                'title': 'How to INSTANTLY Build AI Agents in n8n Using Claude',
                'creator': 'Automation channel',
                'duration': '~25 min',
                'why': ('Use Claude inside n8n to design and wire up an '
                        'agent without writing the workflow manually.'),
                'url': yt('uAtSMEBosGU'),
            },
            {
                'title': 'Agentic Workflows: Full Beginner\'s Guide',
                'creator': 'AI workflow creator',
                'duration': '~40 min',
                'why': ('Three concrete agent patterns plus a self-improving '
                        'workflow built on a "directive orchestration" loop.'),
                'url': yt('bA-WmidVSGo'),
            },
            {
                'title': 'n8n FULL COURSE 6 HOURS (Build & Sell AI Agents)',
                'creator': 'AI automation creator',
                'duration': '~6 h',
                'why': ('Long-form deep dive on building, deploying and '
                        'commercializing agents - from zero to billable.'),
                'url': yt('2GZ2SNXWK-c'),
            },
        ],
    },
    {
        'title': '7. Run Ollama on Azure for Free / Top-Tier Models on Low-Spec PCs',
        'intro': ('When your laptop is too weak for 70B models, offload to '
                  'an Azure VM, Container Apps Serverless GPU, or the free '
                  'tier and SSH/HTTP into Ollama. These videos show the '
                  'Microsoft-blessed paths.'),
        'videos': [
            {
                'title': 'Host LLMs Locally in a Docker Container on Azure',
                'creator': 'freeCodeCamp / community',
                'duration': 'varies',
                'why': ('Spin up an Azure VM, install Docker + Ollama, and '
                        'expose it to your weak laptop over the network.'),
                'url': yt('host LLM Docker Azure Ollama tutorial', search=True),
            },
            {
                'title': 'Deploy Ollama on Azure Container Apps Serverless GPU',
                'creator': 'Microsoft Developer / community',
                'duration': 'varies',
                'why': ('Pay-per-second GPU; great for occasional heavy '
                        'inference without buying hardware.'),
                'url': yt('Ollama Azure Container Apps serverless GPU', search=True),
            },
            {
                'title': 'Open WebUI + Ollama on an Azure VM (Step by Step)',
                'creator': 'Microsoft Tech Community / community',
                'duration': 'varies',
                'why': ('A polished chat UI in front of your remote Ollama '
                        'so the experience matches ChatGPT.'),
                'url': yt('Open WebUI Ollama Azure VM deploy tutorial',
                          search=True),
            },
        ],
    },
    {
        'title': '8. Claude Skills - What They Are & How to Use Them',
        'intro': ('Skills are reusable instructions, scripts and data that '
                  'Claude auto-loads when relevant. Use them to stop pasting '
                  'the same checklist every time and to share workflows '
                  'across your team.'),
        'videos': [
            {
                'title': 'Claude Code Skills Changed Everything (And Nobody Noticed)',
                'creator': 'AI builder channel',
                'duration': '~15 min',
                'why': ('Why Skills matter, where to find them on '
                        'skills.sh, and how the Skill Creator skill works.'),
                'url': yt('epZy_NajGnA'),
            },
            {
                'title': 'How to Build Claude Skills that Generate Revenue (Full Course)',
                'creator': 'Business automation creator',
                'duration': '~60 min',
                'why': ('Practical: a CRM-follow-up skill, slide generation, '
                        'and packaging Skills you can sell to clients.'),
                'url': yt('sduaTkhIm_w'),
            },
            {
                'title': 'I Tried 100+ Claude Code Skills. These 6 Are The Best',
                'creator': 'AI tool reviewer',
                'duration': '~20 min',
                'why': ('Curated short list - saves you the time of '
                        'evaluating dozens of community Skills.'),
                'url': yt('eRS3CmvrOvA'),
            },
            {
                'title': 'Second Brain with Claude Code + Obsidian + Skills',
                'creator': 'Productivity creator',
                'duration': '~30 min',
                'why': ('Concrete non-coding use case: ideation, research '
                        'and organization with auto-loaded Skills.'),
                'url': yt('jYMhDEzNAN0'),
            },
        ],
    },
    {
        'title': '9. What is GitHub - Full Beginner Tutorial',
        'intro': ('GitHub is where source code lives, gets reviewed, and '
                  'gets shipped. These videos teach Git fundamentals (the '
                  'underlying tool) and GitHub the platform together.'),
        'videos': [
            {
                'title': 'Git & GitHub Crash Course for Beginners (2026)',
                'creator': 'freeCodeCamp / Sumit Saha',
                'duration': '~3 h',
                'why': ('The most thorough free crash course - working dir, '
                        'staging, repo, branching, merging, rebase, PRs.'),
                'url': yt('mAFoROnOfHs'),
            },
            {
                'title': 'Version Control & Repositories Explained',
                'creator': 'University-style course',
                'duration': '~1 h',
                'why': ('Builds the mental model first ("why version '
                        'control") before showing any commands.'),
                'url': yt('ZOLI2sFFf3A'),
            },
            {
                'title': 'Git Tutorial - First Project from Scratch',
                'creator': 'Programming creator',
                'duration': '~30 min',
                'why': ('Watch someone create a Python project, configure '
                        'Git, push to GitHub, and explain each step.'),
                'url': yt('6dRZNmKuklk'),
            },
        ],
    },
    {
        'title': '10. Repositories - What They Are & How to Use Them',
        'intro': ('A repository (repo) is the unit of versioned code on '
                  'GitHub. Learn to create, clone, branch, commit, push, '
                  'pull-request and collaborate inside repos.'),
        'videos': [
            {
                'title': 'Git & GitHub Crash Course (Repos Section)',
                'creator': 'freeCodeCamp / Sumit Saha',
                'duration': '~3 h',
                'why': ('Same crash course as Section 9 - the repository '
                        'chapters cover create / clone / push / PR end-to-'
                        'end.'),
                'url': yt('mAFoROnOfHs'),
            },
            {
                'title': 'Beginner Tutorial: Create Your First GitHub Repo',
                'creator': 'Multiple creators',
                'duration': 'varies',
                'why': ('Short, focused walkthroughs of creating, cloning '
                        'and configuring a repo - search picks the freshest.'),
                'url': yt('how to create GitHub repository beginners tutorial',
                          search=True),
            },
            {
                'title': 'Pull Requests, Branches, Merging - Repo Workflows',
                'creator': 'Multiple creators',
                'duration': 'varies',
                'why': ('The everyday team workflow: branch, push, open PR, '
                        'review, merge. Search returns top 2025-2026 hits.'),
                'url': yt('GitHub pull request branch merge tutorial 2025',
                          search=True),
            },
        ],
    },
]


# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------
def make_cover_page():
    p = Page()
    # Decorative bands
    p.rect_fill(0, 0, PAGE_W, PAGE_H, COLOR_WHITE)
    p.rect_fill(0, PAGE_H - 240, PAGE_W, 240, COLOR_PRIMARY)
    p.rect_fill(0, PAGE_H - 254, PAGE_W, 8, COLOR_ACCENT)

    # Eyebrow
    p.text(MARGIN_L, PAGE_H - 110,
           'A CURATED YOUTUBE LEARNING PATH',
           size=10, bold=True, color=(0.85, 0.88, 0.95))

    # Title (two lines)
    p.text(MARGIN_L, PAGE_H - 150,
           'AI Coding & Open-Source LLMs',
           size=28, bold=True, color=COLOR_WHITE)
    p.text(MARGIN_L, PAGE_H - 184,
           'From Claude Code to Ollama, Skills, GitHub & Agents',
           size=16, color=(0.85, 0.88, 0.95))

    # Body intro
    body = (
        'This playbook is a structured, chronological video reading list '
        'covering ten topics in the order a self-taught developer should '
        'tackle them in 2025-2026. Every entry below is a clickable link '
        'that opens the video on YouTube.'
    )
    y = PAGE_H - 320
    for line in wrap_text(body, CONTENT_W, 12):
        p.text(MARGIN_L, y, line, size=12, color=COLOR_TEXT)
        y -= 17

    # Topic chips
    topics = [
        '1. Claude Code basics',
        '2. Alternatives to Claude Code',
        '3. What is Ollama',
        '4. Run Claude Code locally for free',
        '5. Build projects with Claude Code',
        '6. Build AI agents (zero -> hero)',
        '7. Run Ollama on Azure',
        '8. Claude Skills',
        '9. What is GitHub',
        '10. Repositories tutorial',
    ]
    y = PAGE_H - 430
    for t in topics:
        p.rect_fill(MARGIN_L, y - 4, CONTENT_W, 22, COLOR_BG_CARD)
        p.line(MARGIN_L, y - 4, MARGIN_L + 4, y + 18, COLOR_ACCENT, lw=4)
        p.text(MARGIN_L + 14, y + 4, t, size=11, bold=True, color=COLOR_PRIMARY)
        y -= 26

    # Footer
    p.line(MARGIN_L, 110, PAGE_W - MARGIN_R, 110, COLOR_RULE, lw=0.5)
    p.text(MARGIN_L, 92,
           'How to use this PDF',
           size=11, bold=True, color=COLOR_PRIMARY)
    p.text(MARGIN_L, 76,
           'Click any video title or "Watch on YouTube" link.',
           size=10, color=COLOR_TEXT)
    p.text(MARGIN_L, 62,
           'Topics flow from beginner to advanced - read in order for '
           'best results.',
           size=10, color=COLOR_TEXT)
    p.text(MARGIN_L, 30,
           'Compiled %s' % date.today().strftime('%B %d, %Y'),
           size=9, color=COLOR_MUTED)
    return [p]


def make_toc_pages():
    p = Page()
    p.heading_band('Table of Contents',
                   'Ten topics, 30+ hand-picked videos. Click any row to jump '
                   'straight to YouTube.')

    y = PAGE_H - 110
    for s in SECTIONS:
        # Row background
        p.rect_fill(MARGIN_L, y - 6, CONTENT_W, 30, COLOR_BG_CARD)
        p.line(MARGIN_L, y - 6, MARGIN_L + 3, y + 24, COLOR_ACCENT, lw=3)

        title = s['title']
        p.text(MARGIN_L + 12, y + 10, title,
               size=12, bold=True, color=COLOR_PRIMARY)
        n = len(s['videos'])
        right = '%d video%s' % (n, '' if n == 1 else 's')
        w = text_width(right, 10, bold=True)
        p.text(PAGE_W - MARGIN_R - w - 6, y + 10, right,
               size=10, bold=True, color=COLOR_ACCENT)
        y -= 36

    return [p]


def render_video_card(p, x, y, video, max_w):
    """Render one video card and return the y coordinate after it."""
    # Card padding
    pad = 12
    # Tentative measurement: lines for title, creator+duration, why, link
    title_lines = wrap_text(video['title'], max_w - 2 * pad, 12, bold=True)
    why_lines = wrap_text(video['why'], max_w - 2 * pad, 10)
    meta = '%s  -  %s' % (video['creator'], video['duration'])
    meta_lines = wrap_text(meta, max_w - 2 * pad, 9)

    card_h = (pad
              + len(title_lines) * 15
              + 4
              + len(meta_lines) * 12
              + 6
              + len(why_lines) * 13
              + 8
              + 18  # link line
              + pad)

    top = y
    bottom = y - card_h
    # Background card
    p.rect_fill(x, bottom, max_w, card_h, COLOR_BG_CARD)
    p.line(x, bottom, x, top, COLOR_ACCENT, lw=3)

    cy = top - pad - 12
    for line in title_lines:
        p.text(x + pad, cy, line, size=12, bold=True, color=COLOR_PRIMARY)
        cy -= 15

    cy -= 2
    for line in meta_lines:
        p.text(x + pad, cy, line, size=9, color=COLOR_MUTED)
        cy -= 12

    cy -= 4
    for line in why_lines:
        p.text(x + pad, cy, line, size=10, color=COLOR_TEXT)
        cy -= 13

    # Link row
    cy -= 4
    label = 'Watch on YouTube  >>  '
    label_w = text_width(label, 10, bold=True)
    url_disp = video['url']
    # Truncate URL display if too long
    max_url_w = max_w - 2 * pad - label_w - 4
    while text_width(url_disp, 9) > max_url_w and len(url_disp) > 20:
        url_disp = url_disp[:-2]
    if url_disp != video['url']:
        url_disp = url_disp[:-3] + '...'

    p.text(x + pad, cy, label, size=10, bold=True, color=COLOR_ACCENT)
    p.text(x + pad + label_w, cy, url_disp, size=9, color=COLOR_LINK)

    # Whole card is clickable
    p.link(x, bottom, max_w, card_h, video['url'])
    return bottom - 14   # gap between cards


def estimate_card_height(video, max_w):
    pad = 12
    title_lines = wrap_text(video['title'], max_w - 2 * pad, 12, bold=True)
    why_lines = wrap_text(video['why'], max_w - 2 * pad, 10)
    meta = '%s  -  %s' % (video['creator'], video['duration'])
    meta_lines = wrap_text(meta, max_w - 2 * pad, 9)
    return (pad + len(title_lines) * 15 + 4 + len(meta_lines) * 12
            + 6 + len(why_lines) * 13 + 8 + 18 + pad)


def make_section_pages(section, section_num, total_sections):
    pages = []
    p = Page()
    p.heading_band(section['title'],
                   'Topic %d of %d' % (section_num, total_sections))

    y = PAGE_H - 110
    # Intro paragraph
    for line in wrap_text(section['intro'], CONTENT_W, 11):
        p.text(MARGIN_L, y, line, size=11, color=COLOR_TEXT)
        y -= 15
    y -= 8

    # Videos
    for v in section['videos']:
        h = estimate_card_height(v, CONTENT_W)
        if y - h < MARGIN_B + 20:
            pages.append(p)
            p = Page()
            p.heading_band(section['title'] + ' (continued)',
                           'Topic %d of %d' % (section_num, total_sections))
            y = PAGE_H - 110
        y = render_video_card(p, MARGIN_L, y, v, CONTENT_W)

    pages.append(p)
    return pages


def main(out_path):
    pdf = PDF()
    cat_id, pages_id = pdf.add_pages_placeholder()
    pdf.pages_obj_id = pages_id
    pdf.add_font('F1', 'Helvetica')
    pdf.add_font('F2', 'Helvetica-Bold')

    # Build pages
    pages = []
    pages += make_cover_page()
    pages += make_toc_pages()
    for i, s in enumerate(SECTIONS, start=1):
        pages += make_section_pages(s, i, len(SECTIONS))

    # Add footers (skip cover for cleaner look)
    total = len(pages)
    for idx, p in enumerate(pages, start=1):
        if idx == 1:
            continue
        p.page_footer(idx, total)

    # Emit pages
    page_ids = [pdf.emit_page(p, idx) for idx, p in enumerate(pages, start=1)]
    blob = pdf.finalize(page_ids,
                        title='AI Coding & Open-Source LLMs Learning Path',
                        author='Curated YouTube Playlist')

    with open(out_path, 'wb') as f:
        f.write(blob)
    print('Wrote %s (%d pages, %d bytes)'
          % (out_path, total, len(blob)))


if __name__ == '__main__':
    main('/projects/sandbox/ai_coding_learning_path.pdf')
