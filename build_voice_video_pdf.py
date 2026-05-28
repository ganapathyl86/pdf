"""
Builds a second PDF: AI Voice + Video Toolkit for YouTube Storytellers.

Reuses the pure-Python PDF infrastructure (PDF, Page, helpers, colors)
from build_pdf.py - no third-party dependencies.
"""

import sys
import os
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from build_pdf import (
    PDF, Page, wrap_text, text_width,
    PAGE_W, PAGE_H, MARGIN_L, MARGIN_R, MARGIN_B, CONTENT_W,
    COLOR_PRIMARY, COLOR_ACCENT, COLOR_LINK, COLOR_MUTED, COLOR_RULE,
    COLOR_BG_CARD, COLOR_TEXT, COLOR_WHITE,
)


# ===========================================================================
# Tool data
# ===========================================================================
VOICE_TOOLS = [
    {
        'name': 'ElevenLabs',
        'tagline': 'Industry-leading emotional AI voices',
        'desc': ('Most natural-sounding TTS available, with subtle emotional '
                 'inflection. Voice cloning works from as little as one '
                 'minute of audio. The default choice for serious YouTube '
                 'narration.'),
        'free': '~10,000 characters/month (~10 min audio) on the free tier.',
        'best_for': 'Professional storytelling, audiobooks, narrated stories.',
        'url': 'https://elevenlabs.io',
    },
    {
        'name': 'Microsoft Azure Speech (Neural TTS)',
        'tagline': 'Most generous free tier on this list',
        'desc': ('200+ voices in 70+ languages with neural-grade quality. '
                 'Includes built-in style controls (cheerful, sad, angry, '
                 'whispering) for emotional storytelling.'),
        'free': '500,000 characters/month free, forever (Azure free tier).',
        'best_for': 'Long-form content where you need lots of free audio every month.',
        'url': 'https://speech.microsoft.com',
    },
    {
        'name': 'Google Cloud Text-to-Speech',
        'tagline': 'WaveNet voices, large free quota',
        'desc': ('Google\'s WaveNet and Studio voices sound very natural. '
                 'Full SSML support gives fine-grained control over pauses, '
                 'emphasis, and pronunciation.'),
        'free': '~1M Standard chars/month + ~1M WaveNet chars/month for the first year.',
        'best_for': 'Sustainable long-term use, multilingual stories.',
        'url': 'https://cloud.google.com/text-to-speech',
    },
    {
        'name': 'PlayHT (Play.ai)',
        'tagline': '800+ voices, very expressive',
        'desc': ('Realistic AI voices with strong emotional range. Voice '
                 'cloning available. The Play 3.0 model produces very '
                 'expressive output with conversational pacing.'),
        'free': 'Limited free trial credits to test.',
        'best_for': 'Diverse voice options, character voices, dialogue.',
        'url': 'https://play.ht',
    },
    {
        'name': 'Murf AI',
        'tagline': 'Studio-quality narration, polished UX',
        'desc': ('120+ voices in 20+ languages. Built-in studio for '
                 'adjusting pitch, speed and emphasis. Designed for quick '
                 'polished narration without rough edges.'),
        'free': '10 minutes total voice generation on the free plan.',
        'best_for': 'Quick polished narration when ElevenLabs is over budget.',
        'url': 'https://murf.ai',
    },
    {
        'name': 'OpenAI TTS',
        'tagline': '6 voices, very affordable, no subscription',
        'desc': ('OpenAI\'s tts-1 and tts-1-hd models offer 6 distinct '
                 'voices with natural prosody. Pay-per-use only, extremely '
                 'cheap (~$15 per million characters).'),
        'free': '$5 free credits on signup (good for ~330,000 chars).',
        'best_for': 'Tech-savvy users wanting low cost and clean quality.',
        'url': 'https://platform.openai.com/docs/guides/text-to-speech',
    },
    {
        'name': 'LOVO AI',
        'tagline': '500+ voices with emotion sliders',
        'desc': ('Specifically marketed for content creators. 100+ '
                 'languages with emotion sliders (happy, sad, fearful, '
                 'angry, etc.) and a pronunciation editor.'),
        'free': '14-day Pro trial + a basic free plan after that.',
        'best_for': 'Creators who want fine-grained emotion control per line.',
        'url': 'https://lovo.ai',
    },
    {
        'name': 'Resemble AI',
        'tagline': 'Voice cloning specialist',
        'desc': ('Clone any voice with about 25 short samples. Real-time '
                 'voice generation API. Great for cloning your sister\'s '
                 'own voice and reusing it across many videos in different '
                 'languages.'),
        'free': 'Free trial credits to test cloning + generation.',
        'best_for': 'Custom voice creation, recurring narrator identity.',
        'url': 'https://www.resemble.ai',
    },
    {
        'name': 'Descript (Overdub)',
        'tagline': 'Edit voice like a document',
        'desc': ('Type to edit your audio - fix mistakes by editing the '
                 'transcript. Overdub clones your voice. Excellent if your '
                 'sister records herself but wants AI to fill gaps or fix '
                 'flubbed lines.'),
        'free': '1 hour transcription/month + Overdub limits on free tier.',
        'best_for': 'Audio editing + AI gap filling, hybrid human/AI workflows.',
        'url': 'https://www.descript.com',
    },
    {
        'name': 'Speechify',
        'tagline': 'Natural reading voices, browser-friendly',
        'desc': ('Famous for celebrity voices on the paid tier (Snoop Dogg, '
                 'Gwyneth Paltrow). Free version still has solid natural '
                 'voices for narration.'),
        'free': 'Free tier with limited voice selection.',
        'best_for': 'Quick free narration with no setup.',
        'url': 'https://speechify.com',
    },
    {
        'name': 'TTSMaker',
        'tagline': 'Truly free, no signup needed',
        'desc': ('100% free, no account required. 100+ languages with '
                 'multiple voices each. Quality is decent (less expressive '
                 'than ElevenLabs) but the price is unbeatable.'),
        'free': 'Completely free with generous daily limits.',
        'best_for': 'Quick free generation when you do not want to commit.',
        'url': 'https://ttsmaker.com',
    },
    {
        'name': 'NaturalReader',
        'tagline': 'Browser-based, simple',
        'desc': ('Online TTS with realistic AI voices. Free plan good for '
                 'casual use; paid plans unlock premium voices and longer '
                 'output files.'),
        'free': 'Free tier with basic voices.',
        'best_for': 'Browser-only workflow, no install required.',
        'url': 'https://www.naturalreaders.com',
    },
    {
        'name': 'Voicemod TTS',
        'tagline': 'Stylized + character voices',
        'desc': ('Free text-to-speech with celebrity-style and character '
                 'voices. Great for fantasy, horror, comedy, or any '
                 'stylized story rather than straight realistic narration.'),
        'free': 'Free with credit-based usage.',
        'best_for': 'Character voices, styled or fantastical stories.',
        'url': 'https://www.voicemod.net/text-to-speech',
    },
    {
        'name': 'Amazon Polly',
        'tagline': 'Enterprise-grade neural TTS',
        'desc': ('Polly\'s Neural and Long-form voices are very natural. '
                 'The Long-form voices are specifically designed for '
                 'audiobook and podcast narration.'),
        'free': '5M characters/month for the first 12 months (AWS free tier).',
        'best_for': 'Long-form audiobook-style narration with stable quality.',
        'url': 'https://aws.amazon.com/polly',
    },
    {
        'name': 'Open-source: Bark / Coqui XTTS / Kokoro',
        'tagline': 'Free forever, runs on your PC',
        'desc': ('Open-source TTS models you run locally. Bark adds '
                 'laughs/sighs/emotion automatically. Coqui XTTS clones '
                 'voices from short samples. Kokoro is fast and lightweight. '
                 'Need a decent GPU and some technical comfort.'),
        'free': '100% free forever - your hardware is the only cost.',
        'best_for': 'Tech enthusiasts, unlimited usage, full privacy.',
        'url': 'https://github.com/suno-ai/bark',
    },
]

VIDEO_TOOLS = [
    {
        'name': 'InVideo AI',
        'tagline': 'Script-to-video automation, long-form friendly',
        'desc': ('Type a topic or paste a script, get a complete edited '
                 'video with stock footage, voiceover, transitions and '
                 'captions. The closest match to "give me a 25-min video '
                 'from a story" - though it uses stock clips, not generated '
                 'AI clips.'),
        'free': 'Free plan with watermark, ~4 minutes per week.',
        'best_for': 'Long-form story videos with mixed media; fastest first draft.',
        'url': 'https://invideo.io/ai',
    },
    {
        'name': 'Pictory AI',
        'tagline': 'Script to video, fast and clean',
        'desc': ('Convert long scripts into videos with AI-matched stock '
                 'footage. Auto-captions, music and voiceover included. '
                 'Strong choice for narrated story videos.'),
        'free': 'Free trial with 3 video projects.',
        'best_for': 'Quick story-to-video conversion using stock visuals.',
        'url': 'https://pictory.ai',
    },
    {
        'name': 'Runway Gen-3 Alpha / Gen-4',
        'tagline': 'Cinematic AI video, top quality',
        'desc': ('Hollywood-grade text-to-video and image-to-video. Best '
                 'quality on this list, but short clips (5-10 seconds). '
                 'Use for cinematic key moments rather than the whole '
                 'story video.'),
        'free': '125 free credits one-time on signup.',
        'best_for': 'Cinematic key scenes, hero shots, opening/closing.',
        'url': 'https://runwayml.com',
    },
    {
        'name': 'Pika Labs',
        'tagline': 'Easy creative video gen',
        'desc': ('User-friendly text-to-video and image-to-video. Pika 1.5 '
                 'has great motion. Pikaffects add fun transitions (melt, '
                 'explode, inflate, etc.) that fit fairy-tale moments.'),
        'free': 'Free tier with daily credits.',
        'best_for': 'Creative short clips, special-effect shots.',
        'url': 'https://pika.art',
    },
    {
        'name': 'Luma Dream Machine',
        'tagline': 'Free quality, image-to-video that works',
        'desc': ('5-second clips with strong realism and motion. Image-to-'
                 'video is its standout feature: feed it an AI illustration '
                 'of a story scene and it animates the camera and subjects.'),
        'free': '~30 generations/month free.',
        'best_for': 'Animating story illustrations into short clips.',
        'url': 'https://lumalabs.ai/dream-machine',
    },
    {
        'name': 'Kling AI',
        'tagline': 'Long clips, strong physics',
        'desc': ('Up to 10-second clips at 1080p with strong physics and '
                 'motion realism. Daily refreshing free credits make it '
                 'sustainable for a multi-clip story workflow.'),
        'free': 'Daily free credits (refresh every day).',
        'best_for': 'Longer cinematic shots, character animation.',
        'url': 'https://klingai.com',
    },
    {
        'name': 'Hailuo AI (MiniMax)',
        'tagline': 'Free, surprisingly cinematic',
        'desc': ('MiniMax\'s Video-01 generates impressive clips for free. '
                 'Good character consistency and natural movement. One of '
                 'the best free video generators available right now.'),
        'free': 'Generous free credits, no payment card needed.',
        'best_for': 'Free experimentation; hidden gem for new creators.',
        'url': 'https://hailuoai.video',
    },
    {
        'name': 'Haiper AI',
        'tagline': 'Unlimited free with watermark',
        'desc': ('Generate short clips for free with a watermark. The '
                 'unlimited tier means you can produce dozens of background '
                 'loops and B-roll without burning through credits.'),
        'free': 'Unlimited free generations (watermarked).',
        'best_for': 'Lots of background B-roll behind narration.',
        'url': 'https://haiper.ai',
    },
    {
        'name': 'Pixverse AI',
        'tagline': 'Anime + realistic, stylized',
        'desc': ('Strong for stylized output (anime, cartoon, painterly). '
                 'A good fit for fantasy, fairy-tale, or animated story '
                 'content where you do not want photorealism.'),
        'free': 'Free credits that refresh.',
        'best_for': 'Stylized story videos (fantasy, anime, kids).',
        'url': 'https://pixverse.ai',
    },
    {
        'name': 'Vidu AI',
        'tagline': 'Character-consistent video',
        'desc': ('Stand-out feature: upload a character image and generate '
                 'multiple consistent clips with that exact character. '
                 'Excellent if your sister wants the same hero across a '
                 'story series.'),
        'free': 'Daily free credits.',
        'best_for': 'Recurring character stories, episodic content.',
        'url': 'https://www.vidu.studio',
    },
    {
        'name': 'Steve AI',
        'tagline': 'Story to animation',
        'desc': ('Built specifically for animated story videos. Convert a '
                 'text/script into an animated explainer or story video '
                 'with cartoon-style art and characters.'),
        'free': 'Free trial available.',
        'best_for': 'Animated stories, kids content, cartoon style.',
        'url': 'https://www.steve.ai',
    },
    {
        'name': 'HeyGen',
        'tagline': 'AI avatar narrator',
        'desc': ('Realistic AI avatars that lip-sync your script. Use it '
                 'when you want a virtual "host" character on screen '
                 'narrating to the audience instead of a faceless voice.'),
        'free': '~1 credit/day (~1 minute) on the free plan.',
        'best_for': 'Talking-head story narration with a virtual host.',
        'url': 'https://www.heygen.com',
    },
    {
        'name': 'CapCut Dreamina (Jimeng AI)',
        'tagline': 'Free AI video from ByteDance (CapCut/TikTok)',
        'desc': ('Free AI image and video generation from CapCut\'s parent '
                 'company. Tightly integrated with the CapCut editor for '
                 'an end-to-end create-and-edit workflow.'),
        'free': 'Free credits, integrated directly with CapCut.',
        'best_for': 'YouTube creators already editing in CapCut.',
        'url': 'https://dreamina.capcut.com',
    },
    {
        'name': 'Vidnoz AI',
        'tagline': 'All-in-one free toolbox',
        'desc': ('Multiple AI tools on one site: text-to-video, AI avatars, '
                 'face swap, video translator and more. Free tier covers '
                 'basic usage of each.'),
        'free': 'Free plan with daily limits.',
        'best_for': 'All-in-one playground for testing different styles.',
        'url': 'https://www.vidnoz.com',
    },
    {
        'name': 'Genmo (Mochi-1)',
        'tagline': 'Open-source quality video',
        'desc': ('Mochi-1 is an open-source model that rivals proprietary '
                 'tools. Free hosted version available; you can also run '
                 'it on your own GPU later.'),
        'free': 'Free generations on the hosted Genmo site.',
        'best_for': 'Open-source enthusiasts, privacy-conscious creators.',
        'url': 'https://www.genmo.ai',
    },
]

BONUS = {
    'images': [
        {'name': 'Leonardo AI',
         'url': 'https://leonardo.ai',
         'note': '~150 free tokens/day. Strong for fantasy art, character '
                 'designs, and scene illustrations.'},
        {'name': 'Microsoft Designer / Bing Image Creator',
         'url': 'https://www.bing.com/images/create',
         'note': 'Free with a Microsoft account. DALL-E 3 powered, very '
                 'easy to use.'},
        {'name': 'Ideogram',
         'url': 'https://ideogram.ai',
         'note': 'Free credits daily. Best free AI for images that '
                 'contain readable text (titles, signs).'},
        {'name': 'Google Whisk / Gemini Image Gen',
         'url': 'https://gemini.google.com',
         'note': 'Free image generation via the Gemini app, includes '
                 'Imagen models for high quality.'},
        {'name': 'Flux on Pollinations',
         'url': 'https://pollinations.ai',
         'note': 'Free Flux model access. Great photorealism, no signup '
                 'in many cases.'},
    ],
    'music': [
        {'name': 'YouTube Audio Library',
         'url': 'https://www.youtube.com/audiolibrary',
         'note': 'Royalty-free music + sound effects, free for any YouTube '
                 'video. The default choice for new channels.'},
        {'name': 'Pixabay Music',
         'url': 'https://pixabay.com/music',
         'note': 'Free for any use, no attribution needed. Huge library.'},
        {'name': 'Suno AI',
         'url': 'https://suno.com',
         'note': 'Generate original songs / music from a text prompt. '
                 'Free credits daily.'},
        {'name': 'Udio',
         'url': 'https://www.udio.com',
         'note': 'Generate music from prompts. Free tier with daily '
                 'generations.'},
    ],
    'editing': [
        {'name': 'CapCut (free desktop + web)',
         'url': 'https://www.capcut.com',
         'note': 'Free, beginner-friendly, includes AI features '
                 '(auto-captions, voice enhance, background removal).'},
        {'name': 'DaVinci Resolve',
         'url': 'https://www.blackmagicdesign.com/products/davinciresolve',
         'note': 'Free professional editor. Steeper learning curve, but '
                 'Hollywood-grade output is possible.'},
        {'name': 'ClipChamp',
         'url': 'https://clipchamp.com',
         'note': 'Free, included in Windows 11. Browser-based, simple '
                 'drag-and-drop.'},
    ],
    'stock': [
        {'name': 'Pexels Videos',
         'url': 'https://www.pexels.com/videos',
         'note': 'Free stock footage, no attribution required, free for '
                 'commercial use.'},
        {'name': 'Pixabay Videos',
         'url': 'https://pixabay.com/videos',
         'note': 'Free stock footage, free for commercial use.'},
        {'name': 'Coverr',
         'url': 'https://coverr.co',
         'note': 'Beautiful free background videos, mostly cinematic.'},
    ],
}


# ===========================================================================
# Card renderers
# ===========================================================================
def estimate_tool_card_height(tool, max_w):
    pad = 12
    name_lines = wrap_text(tool['name'], max_w - 2 * pad, 13, bold=True)
    tagline_lines = wrap_text(tool['tagline'], max_w - 2 * pad, 9.5)
    desc_lines = wrap_text(tool['desc'], max_w - 2 * pad, 10)
    free_lines = wrap_text('FREE: ' + tool['free'],
                           max_w - 2 * pad, 10, bold=True)
    best_lines = wrap_text('Best for: ' + tool['best_for'],
                           max_w - 2 * pad, 10)
    return (pad
            + len(name_lines) * 16
            + 2
            + len(tagline_lines) * 12
            + 6
            + len(desc_lines) * 13
            + 6
            + len(free_lines) * 13
            + 4
            + len(best_lines) * 13
            + 8
            + 14         # url line
            + pad)


def render_tool_card(p, x, y, tool, max_w):
    pad = 12
    name_lines = wrap_text(tool['name'], max_w - 2 * pad, 13, bold=True)
    tagline_lines = wrap_text(tool['tagline'], max_w - 2 * pad, 9.5)
    desc_lines = wrap_text(tool['desc'], max_w - 2 * pad, 10)
    free_lines = wrap_text('FREE: ' + tool['free'],
                           max_w - 2 * pad, 10, bold=True)
    best_lines = wrap_text('Best for: ' + tool['best_for'],
                           max_w - 2 * pad, 10)

    h = estimate_tool_card_height(tool, max_w)
    top = y
    bottom = y - h

    p.rect_fill(x, bottom, max_w, h, COLOR_BG_CARD)
    p.line(x, bottom, x, top, COLOR_ACCENT, lw=3)

    cy = top - pad - 13
    for ln in name_lines:
        p.text(x + pad, cy, ln, size=13, bold=True, color=COLOR_PRIMARY)
        cy -= 16

    for ln in tagline_lines:
        p.text(x + pad, cy, ln, size=9.5, color=COLOR_MUTED)
        cy -= 12

    cy -= 4
    for ln in desc_lines:
        p.text(x + pad, cy, ln, size=10, color=COLOR_TEXT)
        cy -= 13

    cy -= 4
    for ln in free_lines:
        p.text(x + pad, cy, ln, size=10, bold=True, color=COLOR_ACCENT)
        cy -= 13

    cy -= 2
    for ln in best_lines:
        p.text(x + pad, cy, ln, size=10, color=COLOR_TEXT)
        cy -= 13

    cy -= 4
    label = 'Visit website  >>  '
    label_w = text_width(label, 9.5, bold=True)
    url_disp = tool['url']
    max_url_w = max_w - 2 * pad - label_w - 4
    while text_width(url_disp, 9) > max_url_w and len(url_disp) > 20:
        url_disp = url_disp[:-2]
    if url_disp != tool['url']:
        url_disp = url_disp[:-3] + '...'

    p.text(x + pad, cy, label, size=9.5, bold=True, color=COLOR_ACCENT)
    p.text(x + pad + label_w, cy, url_disp, size=9, color=COLOR_LINK)

    p.link(x, bottom, max_w, h, tool['url'])
    return bottom - 14


# ===========================================================================
# Pages
# ===========================================================================
def make_cover_page():
    p = Page()
    p.rect_fill(0, 0, PAGE_W, PAGE_H, COLOR_WHITE)
    p.rect_fill(0, PAGE_H - 240, PAGE_W, 240, COLOR_PRIMARY)
    p.rect_fill(0, PAGE_H - 254, PAGE_W, 8, COLOR_ACCENT)

    p.text(MARGIN_L, PAGE_H - 110,
           'AI TOOLKIT FOR YOUTUBE STORYTELLERS',
           size=10, bold=True, color=(0.85, 0.88, 0.95))

    p.text(MARGIN_L, PAGE_H - 150,
           'AI Voice + AI Video Tools',
           size=26, bold=True, color=COLOR_WHITE)
    p.text(MARGIN_L, PAGE_H - 184,
           '15 ways to make voice. 15 ways to make video. Free or free trial.',
           size=13, color=(0.85, 0.88, 0.95))

    body = (
        'Built for creators who want to turn original stories into '
        '25-30 minute YouTube videos using AI for the voice narration '
        'and AI for the matching visuals. This guide reviews 30+ free '
        'or free-tier tools, explains the realistic workflow, and '
        'links every tool directly so you can click and start testing today.'
    )
    y = PAGE_H - 320
    for line in wrap_text(body, CONTENT_W, 12):
        p.text(MARGIN_L, y, line, size=12, color=COLOR_TEXT)
        y -= 17

    p.text(MARGIN_L, PAGE_H - 450, "WHAT'S INSIDE",
           size=10, bold=True, color=COLOR_PRIMARY)
    items = [
        '01.  How a 25-30 min story video actually gets made (the realistic workflow)',
        '02.  15 AI voice tools - emotional, human-quality narration',
        '03.  15 AI video tools - text-to-video and image-to-video',
        '04.  Bonus toolkit - AI images, music, editing, stock footage',
    ]
    y = PAGE_H - 478
    for it in items:
        p.rect_fill(MARGIN_L, y - 4, CONTENT_W, 22, COLOR_BG_CARD)
        p.line(MARGIN_L, y - 4, MARGIN_L + 4, y + 18, COLOR_ACCENT, lw=4)
        p.text(MARGIN_L + 14, y + 4, it, size=11,
               bold=True, color=COLOR_PRIMARY)
        y -= 28

    p.line(MARGIN_L, 110, PAGE_W - MARGIN_R, 110, COLOR_RULE, lw=0.5)
    p.text(MARGIN_L, 92, 'How to use this PDF',
           size=11, bold=True, color=COLOR_PRIMARY)
    p.text(MARGIN_L, 76,
           'Click any tool card to open that tool\'s website in your browser.',
           size=10, color=COLOR_TEXT)
    p.text(MARGIN_L, 62,
           'Pick 2-3 tools from each section, test them with the same '
           'script, and keep the favorites.',
           size=10, color=COLOR_TEXT)
    p.text(MARGIN_L, 30,
           'Compiled %s. Free-tier limits change frequently - always '
           'check the website for current details.'
           % date.today().strftime('%B %d, %Y'),
           size=9, color=COLOR_MUTED)
    return [p]


def make_workflow_page():
    p = Page()
    p.heading_band('How a 25-Min Story Video Is Actually Made',
                   'Reality check before we list the tools.')

    intro = (
        'Important: no AI video tool today generates 25 minutes of coherent '
        'video from a story. The best tools cap at 5-10 second clips and '
        'quality drops past that. Here is the real workflow that successful '
        'YouTube story channels use - and that yours can copy.'
    )
    y = PAGE_H - 110
    for line in wrap_text(intro, CONTENT_W, 11):
        p.text(MARGIN_L, y, line, size=11, color=COLOR_TEXT)
        y -= 15
    y -= 8

    steps = [
        ('1.  Write the story (script).',
         'A 25-30 min spoken story is roughly 3,500-4,500 words. Aim for '
         'clear scene breaks every 30-60 seconds.'),
        ('2.  Generate the voice for the WHOLE script with ONE tool.',
         'Pick one voice tool (e.g. ElevenLabs, Azure Neural TTS) and run '
         'the entire script through it in one pass. Keeps the voice '
         'consistent across the whole video.'),
        ('3.  Generate visuals scene by scene.',
         '~80% AI images with a slow zoom/pan (the "Ken Burns effect") + '
         '~20% real AI video clips for cinematic moments. This is how '
         'creators cover 25 minutes of video.'),
        ('4.  Fill the gaps with stock B-roll.',
         'Use Pexels and Pixabay for real footage where AI doesn\'t fit '
         '(a city street, a forest, the ocean, etc.).'),
        ('5.  Edit it all together.',
         'CapCut or DaVinci Resolve (both free) align voice + visuals. '
         'Auto-captions add 30%+ retention on YouTube.'),
        ('6.  Add background music + sound effects.',
         'Royalty-free from YouTube Audio Library or Pixabay. Keep it '
         'quiet (-18 dB) under the voice so the story stays clear.'),
        ('7.  Upload, write a strong title and thumbnail, publish.',
         'Story videos live or die on the thumbnail and the first 30 '
         'seconds. Spend real time on those - they matter more than the '
         'AI tools you used.'),
    ]

    for title, desc in steps:
        wrapped = wrap_text(desc, CONTENT_W - 24, 10)
        card_h = 18 + len(wrapped) * 12 + 10
        if y - card_h < MARGIN_B + 20:
            break  # safety; should fit on one page
        top = y
        bottom = y - card_h
        p.rect_fill(MARGIN_L, bottom, CONTENT_W, card_h, COLOR_BG_CARD)
        p.line(MARGIN_L, bottom, MARGIN_L + 3, top, COLOR_ACCENT, lw=3)
        p.text(MARGIN_L + 12, top - 13, title,
               size=11, bold=True, color=COLOR_PRIMARY)
        cy = top - 27
        for ln in wrapped:
            p.text(MARGIN_L + 12, cy, ln, size=10, color=COLOR_TEXT)
            cy -= 12
        y = bottom - 8

    return [p]


def make_tools_section_pages(title, intro_text, tools, badge):
    pages = []
    p = Page()
    p.heading_band(title, badge)

    y = PAGE_H - 110
    for ln in wrap_text(intro_text, CONTENT_W, 11):
        p.text(MARGIN_L, y, ln, size=11, color=COLOR_TEXT)
        y -= 15
    y -= 8

    for t in tools:
        h = estimate_tool_card_height(t, CONTENT_W)
        if y - h < MARGIN_B + 20:
            pages.append(p)
            p = Page()
            p.heading_band(title + ' (cont.)', badge)
            y = PAGE_H - 110
        y = render_tool_card(p, MARGIN_L, y, t, CONTENT_W)

    pages.append(p)
    return pages


def make_bonus_pages():
    pages = []
    p = Page()
    p.heading_band('Bonus Toolkit',
                   'Images, music, editing and stock footage')

    intro = ('These are the supporting tools your sister will use alongside '
             'the voice and video AI tools above to actually finish a video. '
             'Click any card to open the website.')
    y = PAGE_H - 110
    for ln in wrap_text(intro, CONTENT_W, 11):
        p.text(MARGIN_L, y, ln, size=11, color=COLOR_TEXT)
        y -= 15
    y -= 6

    sub_titles = [
        ('AI Image Generators (for animated illustrations)', 'images'),
        ('Music & SFX (royalty-free + AI generated)',        'music'),
        ('Video Editors (combine voice + visuals)',          'editing'),
        ('Stock Footage (free B-roll)',                      'stock'),
    ]

    for stitle, key in sub_titles:
        # subsection header
        if y - 30 < MARGIN_B + 60:
            pages.append(p)
            p = Page()
            p.heading_band('Bonus Toolkit (cont.)', '...')
            y = PAGE_H - 110
        p.line(MARGIN_L, y - 2, PAGE_W - MARGIN_R, y - 2,
               COLOR_RULE, lw=0.5)
        p.text(MARGIN_L, y + 4, stitle,
               size=12, bold=True, color=COLOR_PRIMARY)
        y -= 22

        for tool in BONUS[key]:
            note_lines = wrap_text(tool['note'], CONTENT_W - 24, 10)
            url_disp = tool['url']
            url_label = 'Visit  >>  '
            url_lw = text_width(url_label, 9.5, bold=True)
            card_h = 14 + len(note_lines) * 13 + 16 + 12
            if y - card_h < MARGIN_B + 20:
                pages.append(p)
                p = Page()
                p.heading_band('Bonus Toolkit (cont.)', '...')
                y = PAGE_H - 110

            top = y
            bottom = y - card_h
            p.rect_fill(MARGIN_L, bottom, CONTENT_W, card_h, COLOR_BG_CARD)
            p.line(MARGIN_L, bottom, MARGIN_L + 3, top, COLOR_ACCENT, lw=2)

            cy = top - 14
            p.text(MARGIN_L + 10, cy, tool['name'],
                   size=11, bold=True, color=COLOR_PRIMARY)
            cy -= 14
            for ln in note_lines:
                p.text(MARGIN_L + 10, cy, ln, size=10, color=COLOR_TEXT)
                cy -= 13
            cy -= 2
            p.text(MARGIN_L + 10, cy, url_label,
                   size=9.5, bold=True, color=COLOR_ACCENT)
            # truncate URL display if needed
            disp = url_disp
            max_url_w = CONTENT_W - 24 - url_lw
            while text_width(disp, 9) > max_url_w and len(disp) > 20:
                disp = disp[:-2]
            if disp != url_disp:
                disp = disp[:-3] + '...'
            p.text(MARGIN_L + 10 + url_lw, cy, disp,
                   size=9, color=COLOR_LINK)

            p.link(MARGIN_L, bottom, CONTENT_W, card_h, tool['url'])
            y = bottom - 8

        y -= 6

    pages.append(p)
    return pages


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
    pages += make_workflow_page()
    pages += make_tools_section_pages(
        'AI Voice Generation Tools',
        'Pick ONE voice tool and run the entire script through it. '
        'That keeps the narrator\'s voice consistent across all 25 minutes. '
        'Try 2-3 of these on the same paragraph and let your sister pick '
        'the voice that feels most human and emotional for her stories.',
        VOICE_TOOLS,
        'Section 2 of 4 - 15 tools, all free or free trial')
    pages += make_tools_section_pages(
        'AI Video Generation Tools',
        'Most of these produce 5-10 second clips. For a 25-min story you '
        'will combine many short AI clips, animated AI images, and stock '
        'B-roll. The first two (InVideo AI, Pictory) are the closest you '
        'will get to "one tool, full video", but they use stock footage '
        'rather than purely generated AI.',
        VIDEO_TOOLS,
        'Section 3 of 4 - 15 tools, all free or free trial')
    pages += make_bonus_pages()

    total = len(pages)
    for idx, page in enumerate(pages, start=1):
        if idx == 1:
            continue
        page.page_footer(idx, total)

    page_ids = [pdf.emit_page(p, idx) for idx, p in enumerate(pages, start=1)]
    blob = pdf.finalize(
        page_ids,
        title='AI Voice + Video Tools for YouTube Storytellers',
        author='Curated AI Toolkit')

    with open(out_path, 'wb') as f:
        f.write(blob)
    print('Wrote %s (%d pages, %d bytes)'
          % (out_path, total, len(blob)))


if __name__ == '__main__':
    main('/projects/sandbox/ai_voice_video_tools_for_youtube.pdf')
