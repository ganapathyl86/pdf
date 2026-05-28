"""
YouTube Story Channel Playbook PDF.

10-section playbook that pairs with the AI voice/video toolkit PDF.
Section 7 (AI Content Rules) gets extra detail and plain-language
DO / DON'T lists, disclosure how-to, and a pre-upload checklist.

Reuses the pure-Python PDF infrastructure from build_pdf.py.
"""

import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from build_pdf import (
    PDF, Page, wrap_text, text_width,
    PAGE_W, PAGE_H, MARGIN_L, MARGIN_R, MARGIN_B, CONTENT_W,
    COLOR_PRIMARY, COLOR_ACCENT, COLOR_LINK, COLOR_MUTED, COLOR_RULE,
    COLOR_BG_CARD, COLOR_TEXT, COLOR_WHITE,
)

# Extra colors specific to this PDF
COLOR_GO    = (0.07, 0.50, 0.25)   # green for "allowed / safe"
COLOR_NO    = (0.78, 0.10, 0.13)   # strong red for "don't / strike risk"
COLOR_GO_BG = (0.92, 0.97, 0.93)
COLOR_NO_BG = (0.99, 0.93, 0.93)
COLOR_TIP_BG = (0.95, 0.95, 0.99)
COLOR_TIP_BORDER = (0.30, 0.40, 0.75)


# ===========================================================================
# Reusable layout helpers
# ===========================================================================
def callout_box(p, x, y, w, lines, color_text, color_bg, color_bar,
                title=None, size=10, line_h=13, pad=10, max_text_w=None):
    """Coloured callout block. Returns the y after the block."""
    if max_text_w is None:
        max_text_w = w - 2 * pad
    title_lines = wrap_text(title, max_text_w, 11, bold=True) if title else []
    body_lines = []
    for ln in lines:
        body_lines.extend(wrap_text(ln, max_text_w - 14, size))

    h = pad + len(title_lines) * 14 + (4 if title_lines else 0) \
        + len(body_lines) * line_h + pad
    top = y
    bottom = y - h
    p.rect_fill(x, bottom, w, h, color_bg)
    p.line(x, bottom, x + 4, top, color_bar, lw=4)
    p.rect_stroke(x, bottom, w, h, color_bar, lw=0.4)

    cy = top - pad - 11
    for ln in title_lines:
        p.text(x + pad, cy, ln, size=11, bold=True, color=color_bar)
        cy -= 14
    if title_lines:
        cy -= 2
    for ln in body_lines:
        p.text(x + pad, cy, '*', size=size, bold=True, color=color_text)
        p.text(x + pad + 10, cy, ln, size=size, color=COLOR_TEXT)
        cy -= line_h
    return bottom - 12


def numbered_steps_block(p, x, y, w, steps, color_bar=COLOR_ACCENT,
                         desc_size=10, title_size=11):
    """Vertical stack of numbered step cards."""
    pad = 10
    for n, (title, body) in enumerate(steps, start=1):
        title_full = '%d.  %s' % (n, title)
        title_lines = wrap_text(title_full, w - 2 * pad, title_size, bold=True)
        body_lines = wrap_text(body, w - 2 * pad, desc_size)
        h = pad + len(title_lines) * 14 + 2 + len(body_lines) * 12 + pad
        top = y
        bottom = y - h
        if bottom < MARGIN_B + 30:
            break
        p.rect_fill(x, bottom, w, h, COLOR_BG_CARD)
        p.line(x, bottom, x + 3, top, color_bar, lw=3)
        cy = top - pad - 11
        for ln in title_lines:
            p.text(x + pad, cy, ln, size=title_size, bold=True,
                   color=COLOR_PRIMARY)
            cy -= 14
        cy -= 2
        for ln in body_lines:
            p.text(x + pad, cy, ln, size=desc_size, color=COLOR_TEXT)
            cy -= 12
        y = bottom - 8
    return y


def linked_resource(p, x, y, label, url, w=None):
    if w is None:
        w = CONTENT_W
    p.text(x, y, label + ': ', size=10, bold=True, color=COLOR_PRIMARY)
    label_w = text_width(label + ': ', 10, bold=True)
    p.text(x + label_w, y, url, size=10, color=COLOR_LINK)
    p.link(x, y - 2, w, 14, url)
    return y - 14


# ===========================================================================
# Section metadata (titles + subtitles for headers + cover/TOC)
# ===========================================================================
SECTIONS_INFO = [
    ('1. Writing Stories That Hold Attention',
     'How to script a 25-30 min story for YouTube.'),
    ('2. Thumbnails: The 80% That Decides Clicks',
     'Free tools and proven templates.'),
    ('3. Titles, Descriptions, Tags & SEO',
     'How viewers actually find you.'),
    ('4. Channel Setup Checklist',
     'Branding, banner, about page, niche.'),
    ('5. The YouTube Algorithm in Plain English',
     'CTR, AVD, suggested-video pipeline.'),
    ('6. Top Story Niches in 2026',
     'What is working right now, with examples.'),
    ('7. AI Content Rules: What is Allowed, What Gets You Struck',
     'The most important section. Read twice.'),
    ('8. Monetization Roadmap',
     'From 0 subs to AdSense to sponsors.'),
    ('9. Analytics: What to Actually Track',
     'YouTube Studio numbers that matter.'),
    ('10. 30-Day Launch Plan',
     'Week-by-week from zero.'),
]


# ---------------------------------------------------------------------------
# Cover
# ---------------------------------------------------------------------------
def make_cover_page():
    p = Page()
    p.rect_fill(0, 0, PAGE_W, PAGE_H, COLOR_WHITE)
    p.rect_fill(0, PAGE_H - 240, PAGE_W, 240, COLOR_PRIMARY)
    p.rect_fill(0, PAGE_H - 254, PAGE_W, 8, COLOR_ACCENT)

    p.text(MARGIN_L, PAGE_H - 110,
           'YOUTUBE PLAYBOOK FOR STORYTELLERS',
           size=10, bold=True, color=(0.85, 0.88, 0.95))
    p.text(MARGIN_L, PAGE_H - 150,
           'YouTube Story Channel Playbook',
           size=24, bold=True, color=COLOR_WHITE)
    p.text(MARGIN_L, PAGE_H - 184,
           '10 sections. Plain-language strategy. AI rules included.',
           size=13, color=(0.85, 0.88, 0.95))

    body = (
        'This is the strategy companion to the AI voice + video toolkit PDF. '
        'The toolkit teaches your sister how to MAKE the videos. This '
        'playbook teaches her how to make videos that actually GROW a '
        'channel - and stay safe under YouTube\'s AI content rules.'
    )
    y = PAGE_H - 320
    for line in wrap_text(body, CONTENT_W, 12):
        p.text(MARGIN_L, y, line, size=12, color=COLOR_TEXT)
        y -= 17

    p.text(MARGIN_L, PAGE_H - 440, "INSIDE",
           size=10, bold=True, color=COLOR_PRIMARY)
    y = PAGE_H - 468
    for title, _sub in SECTIONS_INFO:
        p.rect_fill(MARGIN_L, y - 4, CONTENT_W, 22, COLOR_BG_CARD)
        accent = COLOR_NO if title.startswith('7.') else COLOR_PRIMARY
        p.line(MARGIN_L, y - 4, MARGIN_L + 4, y + 18, accent, lw=4)
        p.text(MARGIN_L + 14, y + 4, title,
               size=10.5, bold=True, color=accent)
        if title.startswith('7.'):
            badge = '   <-- main focus'
            tw = text_width(title, 10.5, bold=True)
            p.text(MARGIN_L + 14 + tw, y + 4, badge,
                   size=9, bold=True, color=COLOR_NO)
        y -= 24

    p.line(MARGIN_L, 80, PAGE_W - MARGIN_R, 80, COLOR_RULE, lw=0.5)
    p.text(MARGIN_L, 62,
           'Compiled %s. YouTube policies change - always confirm '
           'current rules at youtube.com/howyoutubeworks.'
           % date.today().strftime('%B %d, %Y'),
           size=9, color=COLOR_MUTED)
    p.text(MARGIN_L, 46,
           'Practical guidance, not legal advice.',
           size=9, color=COLOR_MUTED)
    return [p]


# ---------------------------------------------------------------------------
# Section 1
# ---------------------------------------------------------------------------
def section_1():
    p = Page()
    p.heading_band(SECTIONS_INFO[0][0], SECTIONS_INFO[0][1])
    y = PAGE_H - 110
    intro = ('A great story written for a book is not the same as a story '
             'that holds attention on YouTube. The format is different. '
             'YouTube punishes slow openings and rewards retention.')
    for ln in wrap_text(intro, CONTENT_W, 11):
        p.text(MARGIN_L, y, ln, size=11, color=COLOR_TEXT); y -= 15
    y -= 6
    steps = [
        ('Hook in the first 30 seconds',
         'Open with the most dramatic moment of the story, OR a question '
         'the viewer needs answered. No long intros. No "hey guys, today '
         'we are going to..." - viewers leave in seconds.'),
        ('Aim for 3,500-4,500 words for a 25-30 min video',
         'Average narration pace is 140-160 words per minute. Write to '
         'that target so the final voice file lands at the right length.'),
        ('Break the story into 30-60 second beats',
         'Every 30-60 seconds something must change: new scene, twist, '
         'reveal, raised stakes. This is what keeps the retention curve up.'),
        ('Use cliffhangers before mid-roll ad slots',
         'Around minute 8-10 and 15-17, end a scene mid-action. The '
         'viewer sits through the ad to find out what happens next.'),
        ('Pay off the hook at the very end',
         'If you opened with a question or dramatic moment, the ending '
         'must answer it. Loose ends kill comments and rewatches.'),
        ('Read it out loud before generating voice',
         'AI voices preserve every awkward sentence. Read the whole '
         'script aloud and rewrite anything that does not flow.'),
    ]
    numbered_steps_block(p, MARGIN_L, y, CONTENT_W, steps)
    return [p]


# ---------------------------------------------------------------------------
# Section 2
# ---------------------------------------------------------------------------
def section_2():
    p = Page()
    p.heading_band(SECTIONS_INFO[1][0], SECTIONS_INFO[1][1])
    y = PAGE_H - 110
    intro = ('Click-through rate (CTR) is decided almost entirely by the '
             'thumbnail and title pair. A 4% vs 8% CTR can be the '
             'difference between 1,000 and 100,000 views on the same video.')
    for ln in wrap_text(intro, CONTENT_W, 11):
        p.text(MARGIN_L, y, ln, size=11, color=COLOR_TEXT); y -= 15
    y -= 8
    steps = [
        ('Free thumbnail tools that are enough',
         'Canva (drag and drop, thousands of free templates), Photopea '
         '(free in-browser Photoshop), Microsoft Designer (free with a '
         'Microsoft account, AI-assisted).'),
        ('Use 1-3 large readable elements only',
         'A face with strong emotion + 2-4 big bold words. If your '
         'thumbnail is unreadable on a phone screen at small size, it is '
         'invisible on YouTube. Test it shrunk to 200 px wide.'),
        ('High contrast and one accent colour',
         'Dark background + bright accent (yellow / red / cyan). Solid '
         'colours beat gradients. Add a thin outline around the subject '
         'so it pops from any background.'),
        ('Curiosity gap, not the answer',
         'Thumbnail should make the viewer wonder, not tell them what '
         'happens. "She walked into the room and..." beats "She found '
         'the killer."'),
        ('A/B test with TubeBuddy or YouTube\'s native A/B test',
         'YouTube now has built-in thumbnail A/B testing in Studio. Use '
         'it. Even 0.5% extra CTR compounds massively over time.'),
    ]
    y = numbered_steps_block(p, MARGIN_L, y, CONTENT_W, steps)
    y = linked_resource(p, MARGIN_L, y - 4,
                        'Free tool', 'https://www.canva.com')
    y = linked_resource(p, MARGIN_L, y,
                        'Free tool', 'https://www.photopea.com')
    return [p]


# ---------------------------------------------------------------------------
# Section 3
# ---------------------------------------------------------------------------
def section_3():
    p = Page()
    p.heading_band(SECTIONS_INFO[2][0], SECTIONS_INFO[2][1])
    y = PAGE_H - 110
    intro = ('Titles are 50% of the click decision. Descriptions and tags '
             'help YouTube understand the video so it can recommend it to '
             'the right viewers.')
    for ln in wrap_text(intro, CONTENT_W, 11):
        p.text(MARGIN_L, y, ln, size=11, color=COLOR_TEXT); y -= 15
    y -= 8
    steps = [
        ('Title formulas that work for story channels',
         '"I [verb] for [time] and what happened was [unexpected]" / '
         '"The [adjective] story of [character/event]" / "[Number] '
         '[things] no one [verbed] until now". Keep titles under 60 '
         'characters so they do not get cut off.'),
        ('Front-load the keyword',
         'Put the most-searched word first. "Horror story | True scary '
         'experience" beats "True scary experience | Horror story" '
         'because the first word weighs the most for search.'),
        ('First two lines of description = mini-pitch',
         'Only the first ~150 characters show above the fold. Use them '
         'to restate the hook. The rest can be timestamps, links, '
         'sponsor info, hashtags.'),
        ('Tags help, but they are minor',
         'YouTube has said tags only meaningfully matter for spelling '
         'corrections. Add 5-10 relevant ones, do not obsess.'),
        ('Use chapters / timestamps once you have them',
         'Add timestamps in the description starting at "0:00 Intro". '
         'YouTube turns them into chapters automatically. They boost '
         'retention and search.'),
        ('Add 2-3 hashtags in the description',
         'Three hashtags at the bottom of the description (e.g. '
         '#scarystory #truestory #horror) appear above the title and '
         'add a small discovery boost.'),
    ]
    numbered_steps_block(p, MARGIN_L, y, CONTENT_W, steps)
    return [p]


# ---------------------------------------------------------------------------
# Section 4
# ---------------------------------------------------------------------------
def section_4():
    p = Page()
    p.heading_band(SECTIONS_INFO[3][0], SECTIONS_INFO[3][1])
    y = PAGE_H - 110
    intro = ('Set this up once, properly, before publishing the first '
             'video. New viewers form an opinion about the channel in '
             'under 10 seconds.')
    for ln in wrap_text(intro, CONTENT_W, 11):
        p.text(MARGIN_L, y, ln, size=11, color=COLOR_TEXT); y -= 15
    y -= 6
    steps = [
        ('Pick a sharp niche, not "stories"',
         '"Horror stories", "True crime stories", "Mythology retold", '
         '"Reddit relationship stories", "Sci-fi shorts", "Bedtime '
         'stories for adults" - each is a niche. Generic "stories" '
         'channels almost never grow.'),
        ('Channel name: 2-3 words, easy to spell',
         'Avoid numbers, underscores and made-up words people will '
         'mistype. The channel handle (@name) should match.'),
        ('Banner: tells viewers what they get',
         '"New scary stories every Friday" or "Mythology of [region], '
         'one episode a week" - one sentence beats a fancy logo.'),
        ('Profile picture: a simple symbol',
         'High-contrast icon that is readable as a tiny circle. Faces '
         'work, logos work, busy designs do not.'),
        ('About page: one paragraph, not a wall of text',
         'What kind of stories, how often, who they are for. Add a '
         'business email if she wants sponsorships later.'),
        ('Channel trailer: 60-90 seconds, only for non-subscribers',
         'Upload a short trailer that auto-plays for new visitors. Set '
         'it under Customisation > Layout in YouTube Studio.'),
    ]
    y = numbered_steps_block(p, MARGIN_L, y, CONTENT_W, steps)
    linked_resource(p, MARGIN_L, y - 4,
                    'Open Studio', 'https://studio.youtube.com')
    return [p]


# ---------------------------------------------------------------------------
# Section 5
# ---------------------------------------------------------------------------
def section_5():
    p = Page()
    p.heading_band(SECTIONS_INFO[4][0], SECTIONS_INFO[4][1])
    y = PAGE_H - 110
    intro = ('YouTube does not "promote" videos as a favour. The algorithm '
             'is just a recommender that asks two questions about every '
             'video: 1) Will viewers click it? 2) Will they keep watching? '
             'Optimise for both and growth is automatic.')
    for ln in wrap_text(intro, CONTENT_W, 11):
        p.text(MARGIN_L, y, ln, size=11, color=COLOR_TEXT); y -= 15
    y -= 8
    steps = [
        ('The two metrics that matter',
         'Click-through rate (CTR) - what % of impressions clicked. '
         'Average view duration (AVD) - how many minutes the average '
         'viewer watched. Strong on both = YouTube shows the video to '
         'more people.'),
        ('Healthy CTR for a story channel',
         '4-10% on the home feed. Below 4% = thumbnail/title problem. '
         'Above 12% sustained usually means small reach is being shown '
         'only to your most engaged subscribers.'),
        ('Healthy AVD',
         'Aim for 50%+ of total length watched. For a 25-min story video '
         'that is 12+ minutes average. 8-10 minutes = the algorithm '
         'will not push it.'),
        ('First 24-48 hours are decisive',
         'Strong engagement early signals "this works" to the algorithm. '
         'Reply to every comment in the first 48 hours. Pin the best '
         'comment as a discussion starter.'),
        ('Suggested-video pipeline beats search',
         'For story channels, most views come from the right-side "Up '
         'next" sidebar, not search. Make videos that play well after '
         'similar videos by other creators.'),
    ]
    numbered_steps_block(p, MARGIN_L, y, CONTENT_W, steps)
    return [p]


# ---------------------------------------------------------------------------
# Section 6
# ---------------------------------------------------------------------------
def section_6():
    p = Page()
    p.heading_band(SECTIONS_INFO[5][0], SECTIONS_INFO[5][1])
    y = PAGE_H - 110
    intro = ('These are story-channel niches that are actively growing on '
             'YouTube right now and pair well with AI voice + AI / stock '
             'visuals. Pick one and own it.')
    for ln in wrap_text(intro, CONTENT_W, 11):
        p.text(MARGIN_L, y, ln, size=11, color=COLOR_TEXT); y -= 15
    y -= 8
    niches = [
        ('Horror / scary stories',
         'Massive evergreen demand. Strong AVD because viewers want the '
         'scare to land. Atmospheric AI visuals (fog, dark hallways) '
         'work great. Watch out for: violence policy.'),
        ('Mythology and folklore retold',
         'Hindu, Greek, Norse, African, Japanese, regional Indian, etc. '
         'Public-domain source material, beautiful visuals. Lower '
         'competition than horror, very loyal viewers.'),
        ('True-crime narrative',
         'Big audience, but YouTube tightly polices misinformation and '
         'graphic content. Stick to closed cases, cite sources, never '
         'speculate about real people who were not convicted.'),
        ('Reddit relationship / AITA stories',
         'Easy to script, very high CTR if hook is strong. Use a '
         '"story narrator" AI voice. Always credit the original Reddit '
         'thread and use public-license content.'),
        ('Sci-fi / dystopian shorts',
         'Original short fiction. Less crowded than horror or true crime. '
         'Pairs perfectly with AI video for cinematic visuals.'),
        ('Bedtime / sleep stories for adults',
         'Calm narration, slow pacing, soft visuals. Long watch time '
         '(viewers fall asleep with it on). Surprisingly profitable due '
         'to length.'),
        ('Historical "what really happened" stories',
         'Hidden history, lesser-known events, regional history. Public '
         'domain primary sources, very SEO-friendly titles.'),
        ('Mythology x modern retellings',
         'Indian gods in modern settings, Greek myths as office politics, '
         'etc. Distinctive angle that stands out in recommendations.'),
    ]
    for title, body in niches:
        title_lines = wrap_text(title, CONTENT_W - 24, 11, bold=True)
        body_lines = wrap_text(body, CONTENT_W - 24, 10)
        h = 10 + len(title_lines) * 13 + 2 + len(body_lines) * 12 + 10
        if y - h < MARGIN_B + 20:
            break
        top = y; bottom = y - h
        p.rect_fill(MARGIN_L, bottom, CONTENT_W, h, COLOR_BG_CARD)
        p.line(MARGIN_L, bottom, MARGIN_L + 3, top, COLOR_ACCENT, lw=3)
        cy = top - 14
        for ln in title_lines:
            p.text(MARGIN_L + 12, cy, ln, size=11, bold=True,
                   color=COLOR_PRIMARY); cy -= 13
        cy -= 2
        for ln in body_lines:
            p.text(MARGIN_L + 12, cy, ln, size=10, color=COLOR_TEXT)
            cy -= 12
        y = bottom - 6
    return [p]


# ---------------------------------------------------------------------------
# Section 7 (showcase, 4 pages)
# ---------------------------------------------------------------------------
def section_7():
    pages = []

    # Page 7-A: overview + simple yes/no answer
    p = Page()
    p.heading_band('7. AI Content Rules: What is Allowed',
                   'Plain-language guide. Section 1 of 4.')
    y = PAGE_H - 110
    y = callout_box(
        p, MARGIN_L, y, CONTENT_W,
        ['Original story written by your sister (or properly licensed).',
         'AI voice generated by a TTS tool (NOT a clone of a real person).',
         'AI / stock visuals of fictional characters and places.',
         'Disclosed honestly when you upload (one checkbox in YT Studio).'],
        color_text=COLOR_GO, color_bg=COLOR_GO_BG, color_bar=COLOR_GO,
        title='QUICK ANSWER: yes, your channel idea is allowed if all of these are true:',
    )
    y = callout_box(
        p, MARGIN_L, y, CONTENT_W,
        ['ORIGINALITY: the story is hers. Not scraped, not someone '
         'else\'s book read aloud, not a re-upload of another channel.',
         'HONESTY: she discloses AI use when YouTube asks (the '
         '"Altered or synthetic content" toggle when uploading).',
         'NO REAL PEOPLE: no AI voice that sounds like a real person, '
         'no AI image / video of a real person, without that person\'s '
         'written consent.'],
        color_text=COLOR_PRIMARY, color_bg=COLOR_TIP_BG,
        color_bar=COLOR_TIP_BORDER,
        title='THE 3 RULES THAT KEEP YOU SAFE',
    )
    note = ('YouTube updated its monetization (YPP) rules in 2025 to '
            'specifically target "mass-produced and repetitive" AI '
            'content. Plenty of channels have been demonetized overnight. '
            'This is why the next 3 pages go deep.')
    y -= 4
    for ln in wrap_text(note, CONTENT_W, 10):
        p.text(MARGIN_L, y, ln, size=10, color=COLOR_MUTED); y -= 12
    pages.append(p)

    # Page 7-B: ALLOWED list
    p = Page()
    p.heading_band('7. AI Content Rules: ALLOWED',
                   'Things you can absolutely do. Section 2 of 4.')
    y = PAGE_H - 110
    intro = ('These are confirmed allowed by YouTube\'s current rules as '
             'of 2026. Each is something a successful AI-assisted story '
             'channel does every day.')
    for ln in wrap_text(intro, CONTENT_W, 11):
        p.text(MARGIN_L, y, ln, size=11, color=COLOR_TEXT); y -= 15
    y -= 6
    allowed = [
        'Use AI voice generators (ElevenLabs, Azure TTS, etc.) to '
        'narrate original fictional stories.',
        'Use AI images and AI video of fictional, made-up characters, '
        'creatures and places.',
        'Use stock footage from Pexels, Pixabay or Coverr to fill in '
        'real-world B-roll.',
        'Use AI to help WRITE or edit the story, as long as the final '
        'product is original and your sister stands behind it.',
        'Translate her own videos into other languages with AI dubbing '
        '(YouTube has a built-in feature for this).',
        'Generate background music with Suno, Udio, or any AI music '
        'tool (read each tool\'s commercial-use terms).',
        'Use her own real voice + AI cleanup (Descript Overdub) to fix '
        'flubbed lines.',
        'Earn money on AI-assisted content (yes, monetisation is '
        'allowed) as long as it is original and not "mass produced".',
        'Use AI-generated thumbnails and titles, as long as they are '
        'not misleading about the content.',
    ]
    callout_box(
        p, MARGIN_L, y, CONTENT_W, allowed,
        color_text=COLOR_GO, color_bg=COLOR_GO_BG, color_bar=COLOR_GO,
        title='ALLOWED - safe to do on a story channel',
    )
    pages.append(p)

    # Page 7-C: BANNED / strike risk
    p = Page()
    p.heading_band('7. AI Content Rules: STRIKE RISK',
                   'Things to never do. Section 3 of 4.')
    y = PAGE_H - 110
    intro = ('Each of these can result in a video removal, a Community '
             'Guidelines strike, demonetisation, or a full channel ban. '
             'Three strikes in 90 days deletes the channel.')
    for ln in wrap_text(intro, CONTENT_W, 11):
        p.text(MARGIN_L, y, ln, size=11, color=COLOR_TEXT); y -= 15
    y -= 6
    banned = [
        'Cloning a real person\'s voice (celebrity, politician, friend, '
        'YouTuber) without their written consent.',
        'Generating AI images or video of real people in fake situations '
        '(deepfakes). Especially serious for politicians and minors.',
        'AI-generated content showing real elections, real wars, or real '
        'health topics with false information.',
        'Re-uploading another creator\'s video with an AI voiceover or '
        'AI translation (without permission).',
        'Reading a copyrighted book / story aloud with AI voice (you do '
        'not own the rights to the words).',
        'Sexual content of any kind, including AI-generated. Sexual '
        'content involving anyone who looks like a minor: instant ban '
        'AND criminal liability.',
        'Hate speech or harassment, even when written or voiced by AI. '
        'The AI is not a defence.',
        'Misleading thumbnails - AI image of a celebrity that the video '
        'is not actually about.',
        'Channels made of pure AI slop: silent slideshows of stock '
        'images + AI voice + zero original commentary or storytelling. '
        'This is the YPP "mass produced and repetitive" rule.',
        'Impersonating another YouTube channel\'s name or branding to '
        'steal their viewers.',
    ]
    callout_box(
        p, MARGIN_L, y, CONTENT_W, banned,
        color_text=COLOR_NO, color_bg=COLOR_NO_BG, color_bar=COLOR_NO,
        title='STRIKE / BAN RISK - never do these',
    )
    pages.append(p)

    # Page 7-D: Disclosure how-to + pre-upload checklist
    p = Page()
    p.heading_band('7. AI Content Rules: DISCLOSE + CHECKLIST',
                   'Disclosure how-to and a pre-upload checklist. Section 4 of 4.')
    y = PAGE_H - 110
    intro = ('YouTube requires disclosure when content is "altered or '
             'synthetic AND looks realistic". Story channels with AI '
             'voice + AI visuals usually need to tick this box. It does '
             'NOT hurt your reach. Hiding it can.')
    for ln in wrap_text(intro, CONTENT_W, 11):
        p.text(MARGIN_L, y, ln, size=11, color=COLOR_TEXT); y -= 15
    y -= 4
    y = callout_box(
        p, MARGIN_L, y, CONTENT_W,
        ['Open the video upload screen in YouTube Studio.',
         'Scroll to "Altered content" (under Details).',
         'Select "Yes, content contains altered or synthetic media that '
         'seems realistic" if the video uses AI voice or realistic AI '
         'visuals.',
         'YouTube adds a small label in the description. That is it.',
         'Optional but recommended: also write "AI voice / AI visuals '
         'used" in the first lines of the description.'],
        color_text=COLOR_PRIMARY, color_bg=COLOR_TIP_BG,
        color_bar=COLOR_TIP_BORDER,
        title='HOW TO DISCLOSE (60 seconds)',
    )

    # Pre-upload checklist
    checklist = [
        'Story is mine (or properly licensed / public domain).',
        'AI voice used is a generic voice, NOT a clone of a real person.',
        'AI images / video do not depict real people without consent.',
        'No misinformation about real elections, wars or health.',
        '"Altered or synthetic content" toggle is set correctly.',
        'Title and thumbnail accurately represent the video.',
        'Music and sound effects are licensed (YouTube Audio Library, '
        'Pixabay or paid licence on file).',
    ]
    pad = 10
    h = pad + 18 + len(checklist) * 16 + pad
    top = y; bottom = y - h
    p.rect_fill(MARGIN_L, bottom, CONTENT_W, h, COLOR_GO_BG)
    p.line(MARGIN_L, bottom, MARGIN_L + 4, top, COLOR_GO, lw=4)
    p.rect_stroke(MARGIN_L, bottom, CONTENT_W, h, COLOR_GO, lw=0.4)
    p.text(MARGIN_L + pad, top - pad - 11,
           'PRE-UPLOAD CHECKLIST (tick all 7 before publishing)',
           size=11, bold=True, color=COLOR_GO)
    cy = top - pad - 28
    for item in checklist:
        p.rect_stroke(MARGIN_L + pad, cy - 1, 9, 9, COLOR_GO, lw=0.6)
        for i, ln in enumerate(wrap_text(item, CONTENT_W - 2 * pad - 18, 10)):
            p.text(MARGIN_L + pad + 16, cy, ln, size=10, color=COLOR_TEXT)
            cy -= 12
        cy -= 4
    y = bottom - 12

    y = linked_resource(p, MARGIN_L, y, 'Official AI policy',
                        'https://support.google.com/youtube/answer/14328491')
    y = linked_resource(p, MARGIN_L, y, 'Community Guidelines',
                        'https://support.google.com/youtube/answer/72857')
    y = linked_resource(p, MARGIN_L, y, 'YPP rules',
                        'https://support.google.com/youtube/answer/72851')
    pages.append(p)
    return pages


# ---------------------------------------------------------------------------
# Section 8
# ---------------------------------------------------------------------------
def section_8():
    p = Page()
    p.heading_band(SECTIONS_INFO[7][0], SECTIONS_INFO[7][1])
    y = PAGE_H - 110
    intro = ('Money on YouTube comes from 4 sources, in this order. '
             'AdSense first, then sponsors, then memberships, then '
             'product / affiliate.')
    for ln in wrap_text(intro, CONTENT_W, 11):
        p.text(MARGIN_L, y, ln, size=11, color=COLOR_TEXT); y -= 15
    y -= 6
    steps = [
        ('YPP eligibility (the first goal)',
         '1,000 subscribers + 4,000 watch hours in the last 12 months '
         'OR 1,000 subscribers + 10M Shorts views in 90 days. Apply '
         'inside YouTube Studio. AdSense pays out from there.'),
        ('Realistic AdSense for story channels',
         'Long-form story content (10+ min) typically pays $2-8 per '
         '1,000 views (RPM) in tier-1 countries, $0.5-2 in tier-2. '
         'Sleep / bedtime stories often hit higher because of session '
         'length.'),
        ('Sponsorships start small but pay better than ads',
         'Reach out to small AI tool brands (NordVPN-style sponsors '
         'wait until ~10K subs). $10-30 per 1,000 views is a normal '
         'mid-tier sponsorship rate.'),
        ('Channel memberships and Super Thanks',
         'Once monetised, viewers can pay $0.99-$9.99/mo for member '
         'badges and bonus content. Loyal story-channel audiences tend '
         'to support memberships well.'),
        ('Affiliate links + own products later',
         'Once she has 5-10K subs, audiobook versions of her stories on '
         'Audible / Spotify, Patreon, or her own site become real '
         'income. Stories scale because she owns the content.'),
    ]
    numbered_steps_block(p, MARGIN_L, y, CONTENT_W, steps)
    return [p]


# ---------------------------------------------------------------------------
# Section 9
# ---------------------------------------------------------------------------
def section_9():
    p = Page()
    p.heading_band(SECTIONS_INFO[8][0], SECTIONS_INFO[8][1])
    y = PAGE_H - 110
    intro = ('YouTube Studio shows hundreds of numbers. 90% are noise. '
             'These are the 5 your sister should actually look at after '
             'every upload.')
    for ln in wrap_text(intro, CONTENT_W, 11):
        p.text(MARGIN_L, y, ln, size=11, color=COLOR_TEXT); y -= 15
    y -= 8
    steps = [
        ('Click-through rate (CTR)',
         'Where: Studio > Content > video > Reach. Healthy: 4-10%. '
         'Below 4% = thumbnail or title problem. Test new thumbnails '
         'with Studio\'s built-in A/B test.'),
        ('Average view duration (AVD) and average percentage viewed',
         'Where: Studio > Content > video > Engagement. Aim for 50%+ '
         'percentage viewed. Watch the audience-retention graph and '
         'find the cliffs - those are where the story dragged.'),
        ('Returning vs new viewers',
         'Where: Studio > Audience. Early on this should be mostly new. '
         'After 3-4 months, returning viewers should grow. Returning '
         'viewers = a real channel.'),
        ('Top traffic sources',
         'Where: Studio > Reach > Traffic source types. For story '
         'channels, "Suggested videos" should grow fastest. If it is '
         '"External" only, the algorithm has not picked you up yet.'),
        ('Subscriber-from-this-video count',
         'Where: Studio > Content > video > Audience. A video that '
         'converted 1%+ of viewers into subscribers is a winner - '
         'make more like it.'),
    ]
    numbered_steps_block(p, MARGIN_L, y, CONTENT_W, steps)
    return [p]


# ---------------------------------------------------------------------------
# Section 10
# ---------------------------------------------------------------------------
def section_10():
    p = Page()
    p.heading_band(SECTIONS_INFO[9][0], SECTIONS_INFO[9][1])
    y = PAGE_H - 110
    intro = ('A concrete 4-week launch plan. Do these in order. Skip '
             'nothing in week 1, even if it feels boring.')
    for ln in wrap_text(intro, CONTENT_W, 11):
        p.text(MARGIN_L, y, ln, size=11, color=COLOR_TEXT); y -= 15
    y -= 6
    steps = [
        ('Week 1 - Niche + setup',
         'Pick exactly ONE niche from Section 6. Create the channel, '
         'banner, profile pic, About text. Watch 5-10 top channels in '
         'the same niche, note their thumbnail patterns and title '
         'lengths.'),
        ('Week 2 - Make 3 videos before launching',
         'Write 3 full scripts. Generate voice for all 3 in one tool. '
         'Build visuals + edit. Do NOT publish yet. Having 3 ready '
         'lets you maintain a schedule even when life gets busy.'),
        ('Week 3 - Launch + community',
         'Publish video 1. Set a fixed upload day (Friday 6 PM works '
         'well for stories). Reply to every comment within 48 hours. '
         'Pin the most interesting comment. Start scripting video 4.'),
        ('Week 4 - Iterate based on first numbers',
         'Look at CTR and AVD on video 1. Update the thumbnail or '
         'first 30 seconds if either is weak. Publish video 2. Start '
         'noting which scenes get the highest retention.'),
        ('After day 30',
         'Lock in a weekly upload schedule. After 10-15 videos, '
         're-evaluate niche fit. Channels that quit before 20 uploads '
         'almost never grow. Channels that publish 30+ in a year '
         'usually break through.'),
    ]
    numbered_steps_block(p, MARGIN_L, y, CONTENT_W, steps)
    return [p]


# ===========================================================================
# Build
# ===========================================================================
def main(out_path):
    pdf = PDF()
    pdf.add_pages_placeholder()
    pdf.pages_obj_id = 2
    pdf.add_font('F1', 'Helvetica')
    pdf.add_font('F2', 'Helvetica-Bold')

    pages = []
    pages += make_cover_page()
    pages += section_1()
    pages += section_2()
    pages += section_3()
    pages += section_4()
    pages += section_5()
    pages += section_6()
    pages += section_7()
    pages += section_8()
    pages += section_9()
    pages += section_10()

    total = len(pages)
    for idx, page in enumerate(pages, start=1):
        if idx == 1:
            continue
        page.page_footer(idx, total)

    page_ids = [pdf.emit_page(p, idx)
                for idx, p in enumerate(pages, start=1)]
    blob = pdf.finalize(
        page_ids,
        title='YouTube Story Channel Playbook',
        author='Curated 10-section playbook')

    with open(out_path, 'wb') as f:
        f.write(blob)
    print('Wrote %s (%d pages, %d bytes)' % (out_path, total, len(blob)))


if __name__ == '__main__':
    main('/projects/sandbox/youtube_story_channel_playbook.pdf')
