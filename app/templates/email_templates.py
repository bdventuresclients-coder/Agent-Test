"""
Pre-written, proven cold outreach templates.
Placeholders: {first_name}, {company}, {title}, {sender_name}, {calendly_link}
"""

TEMPLATES = [
    {
        "id": "saas-pain-1",
        "name": "SaaS – Pain Point Hook",
        "tags": ["saas", "outreach", "step-1"],
        "subject": "Quick question, {first_name}",
        "body_html": """\
<p>Hi {first_name},</p>
<p>Most {title}s I talk to at companies like {company} are dealing with one of two things — either their team is spending hours on manual work that should be automated, or they're flying blind on data that should be obvious.</p>
<p>Does either of those sound familiar?</p>
<p>I'd love to share what we've done for similar teams in 15 minutes — happy to send over a few times if that's useful.</p>
<p>Best,<br>{sender_name}</p>""",
    },
    {
        "id": "saas-follow-2",
        "name": "SaaS – Follow-up #1 (Value Add)",
        "tags": ["saas", "follow-up", "step-2"],
        "subject": "Re: Quick question, {first_name}",
        "body_html": """\
<p>Hi {first_name},</p>
<p>Wanted to resurface this in case it got buried.</p>
<p>We recently helped a similar company cut their [process] time by 40% in the first 30 days. Happy to walk you through exactly how.</p>
<p>Worth 15 minutes?</p>
<p>Best,<br>{sender_name}</p>""",
    },
    {
        "id": "saas-breakup-3",
        "name": "SaaS – Break-up Email",
        "tags": ["saas", "follow-up", "step-3", "breakup"],
        "subject": "Closing the loop",
        "body_html": """\
<p>Hi {first_name},</p>
<p>I'll keep this brief — I've reached out a couple of times and haven't heard back, so I'll assume the timing isn't right.</p>
<p>If things change and you ever want to explore how we help teams like {company}, feel free to grab time here: {calendly_link}</p>
<p>Wishing you a great quarter,<br>{sender_name}</p>""",
    },
    {
        "id": "agency-roi-1",
        "name": "Agency – ROI-Focused Intro",
        "tags": ["agency", "outreach", "step-1"],
        "subject": "{first_name} — saw {company}'s growth",
        "body_html": """\
<p>Hi {first_name},</p>
<p>I noticed {company} has been growing fast — congrats on that.</p>
<p>We help companies at your stage turn their marketing spend into predictable pipeline. Most clients see a 3–5x improvement in qualified leads within 60 days.</p>
<p>Would it make sense to show you what that could look like for {company}?</p>
<p>Best,<br>{sender_name}</p>""",
    },
    {
        "id": "agency-follow-2",
        "name": "Agency – Follow-up #1",
        "tags": ["agency", "follow-up", "step-2"],
        "subject": "One idea for {company}",
        "body_html": """\
<p>Hi {first_name},</p>
<p>I put together one specific idea for {company} based on what I've seen work in your space. Takes 2 minutes to look at.</p>
<p>Want me to send it over?</p>
<p>Best,<br>{sender_name}</p>""",
    },
    {
        "id": "b2b-services-1",
        "name": "B2B Services – Problem/Solution",
        "tags": ["b2b", "services", "step-1"],
        "subject": "How {company} handles [problem]?",
        "body_html": """\
<p>Hi {first_name},</p>
<p>Quick question — how is {company} currently handling [specific problem your service solves]?</p>
<p>The reason I ask: we've built a solution that lets teams like yours [key benefit] without [common pain/tradeoff].</p>
<p>Open to a quick 20-min call to see if it's a fit?</p>
<p>Best,<br>{sender_name}</p>""",
    },
    {
        "id": "b2b-social-proof-1",
        "name": "B2B – Social Proof Opener",
        "tags": ["b2b", "social-proof", "step-1"],
        "subject": "How [Similar Company] achieved [Result]",
        "body_html": """\
<p>Hi {first_name},</p>
<p>[Similar Company] was struggling with [problem] — within 90 days of working with us, they [specific result].</p>
<p>I think we could do something similar for {company}. Would you be open to a 15-minute call to explore it?</p>
<p>Here's my calendar if easier: {calendly_link}</p>
<p>Thanks,<br>{sender_name}</p>""",
    },
    {
        "id": "recruiting-1",
        "name": "Recruiting – Passive Candidate Outreach",
        "tags": ["recruiting", "step-1"],
        "subject": "Opportunity at [Company] — {first_name}",
        "body_html": """\
<p>Hi {first_name},</p>
<p>I came across your profile and was impressed by your background in [area] at {company}.</p>
<p>We're building out our [team] at [Your Company] and looking for someone with exactly your experience. The role comes with [key benefit — remote, comp, mission, etc.].</p>
<p>Even if you're not actively looking, would you be open to a 15-minute conversation?</p>
<p>Best,<br>{sender_name}</p>""",
    },
    {
        "id": "short-pattern-interrupt-1",
        "name": "Pattern Interrupt – Ultra Short",
        "tags": ["outreach", "pattern-interrupt", "step-1"],
        "subject": "Weird question",
        "body_html": """\
<p>Hi {first_name},</p>
<p>Would it be crazy to spend 15 minutes together to see if we can help {company} [achieve key outcome]?</p>
<p>If yes — {calendly_link}</p>
<p>Best,<br>{sender_name}</p>""",
    },
    {
        "id": "follow-up-bump",
        "name": "Universal Bump Follow-up",
        "tags": ["follow-up", "universal", "step-2"],
        "subject": "Re: (bumping this up)",
        "body_html": """\
<p>Hi {first_name},</p>
<p>Bumping this up in case it got lost. Worth a quick chat?</p>
<p>Best,<br>{sender_name}</p>""",
    },
]


def get_all_templates() -> list[dict]:
    return TEMPLATES


def get_template_by_id(template_id: str) -> dict | None:
    return next((t for t in TEMPLATES if t["id"] == template_id), None)
