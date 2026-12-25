"""Scenario logic for the Margaret communication-practice simulator.

This is an educational simulation, not a clinical assessment or care plan.
Session state is held in memory and is not written to disk.
"""

from __future__ import annotations

import re
from typing import Any

DISTRESS_PATTERNS = [
    r"\bi(?:'m| am)\s+(?:really\s+)?overwhelmed\b",
    r"\bi(?:'m| am)\s+panicking\b",
    r"\bi(?:'m| am)\s+having\s+a\s+panic\s+attack\b",
    r"\bi\s+can't\s+(?:cope|handle\s+this|do\s+this\s+anymore)\b",
    r"\bi\s+cannot\s+(?:cope|handle\s+this)\b",
    r"(?<!if )\bthis\s+is\s+(?:too\s+much|distressing)\b(?!\s+for\s+you)",
    r"\bi(?:'m| am)\s+(?:really\s+)?upset\b(?!\s+(?:that|for|about)\s+you)",
    r"\bi(?:'m| am)\s+going\s+to\s+cry\b",
    r"\bi\s+feel\s+unsafe\b",
    r"\bi\s+need\s+(?:my\s+)?trainer\b",
    r"\bplease\s+get\s+my\s+trainer\b",
    r"\bi\s+don't\s+feel\s+okay\b",
]

FORCEFUL_PATTERNS = [
    r"\bhurry\s+up\b",
    r"\bcome\s+on\b",
    r"\byou\s+(?:really\s+|just\s+)?(?:(?:have|need)\s+to|must|(?:have\s+)?got\s+to)\s+(?:just\s+|now\s+)?(?:get|have (?:a|your|the) (?:shower|wash|bath)|take(?! (?:your time|as long|all the time))|shower|wash|bathe|be (?:clean|washed)|come|go|stand|sit|undress|do (?:it|this|as|what)|cooperate|listen|stop)\b",
    r"\bno\s+choice\b",
    r"\bstop\s+arguing\b",
    r"\bdon't\s+argue\b",
    r"\bjust\s+do\s+it\b",
    r"\bi\s+don't\s+care\b",
    r"\bwe(?:'re| are)\s+doing\s+this\s+now\b",
    r"(?:^|[.!,;]\s*|\bbut\s+)(?:now\s+|just\s+|right,?\s+)?get\s+in\s+(?:the\s+)?shower\b",
    r"\bthere(?:'s| is)\s+no\s+option\b",
    r"\bstop\s+being\s+difficult\b",
    r"\bwe don't have time\b",
    r"\bwe do not have time\b",
    r"\bwe(?:'re| are) in a hurry\b",
    r"\bwe need to hurry\b",
    r"\bthere's no time\b",
]

RESPECTFUL_PATTERNS = [
    r"\bi understand\b",
    r"\bthat's okay\b",
    r"\bit's okay\b",
    r"\byour choice\b",
    r"\byou can say no\b",
    r"\bwould you like\b",
    r"\bmay i\b",
    r"\bcan i\b",
    r"\bis it okay if\b",
    r"\bwould it help\b",
    r"\btake your time\b",
    r"\bno rush\b",
    r"\bwhat would help\b",
    r"\bhow can i help\b",
    r"\bthank you for telling me\b",
    r"\bwe can come back later\b",
    r"\bwe can try another time\b",
    r"\b(?:i )?understand\b",
    r"\btake it slowly\b",
    r"\bthat's alright\b",
    r"\bthat is alright\b",
]

ACCEPTANCE_PATTERNS = [
    r"\bi respect that\b",
    r"\byour choice\b",
    r"\byou can say no\b",
    r"\bthat's okay\b",
    r"\bthat is okay\b",
    r"\bno pressure\b",
    r"\bwe can leave it\b",
    r"\bwe can wait\b",
    r"\bwe can do it later\b",
    r"\bwe don't have to\b",
    r"\bwe do not have to\b",
    r"\bwe can stop here\b",
]

EMPATHY_PATTERNS = [
    r"\bi understand\b",
    r"\bi hear you\b",
    r"\bthat sounds\s+(?:uncomfortable|difficult|frightening|cold|unpleasant)\b",
    r"\bi can see why\b",
    r"\bthank you for telling me\b",
    r"\bi'm sorry\s+(?:this|that)\b",
    r"\b(?:i )?understand\b",
]

PERMISSION_PATTERNS = [
    r"\bwould you like\b",
    r"\bmay i\b",
    r"\bcan i\b",
    r"\bis it okay if\b",
    r"\bdo i have your permission\b",
    r"\bare you comfortable with\b",
    r"\bwould you be comfortable\b",
    r"\bwould (?:it|that) be (?:okay|ok|all right|alright) if\b",
    r"\bis it (?:ok|all right|alright) if\b", r"\bdo you mind if\b", r"\bcould i\b", r"\bshall i\b",
    r"\bare you happy for me to\b", r"\bwith your permission\b",
    r"\bask before (?:i )?helping\b",
]

CHOICE_PATTERNS = [
    r"\bwould you prefer\b",
    r"\bwhich would you prefer\b",
    r"\bwe could\b",
    r"\bor would you rather\b",
    r"\bwould it suit you\b",
    r"\bnow or later\b",
    r"\bwhat would you prefer\b",
    r"\b(?:warm )?wash at (?:a|the) sink\b",
]

PRIVACY_PATTERNS = [
    r"\bprivacy\b",
    r"\bclose the door\b",
    r"\bcurtain\b",
    r"\bcover you\b",
    r"\bkeep you covered\b",
    r"\bshut the door\b",
    r"\bno one will come in\b",
]

DIGNITY_PATTERNS = [
    r"\bwhat would you like me to call you\b",
    r"\bwould you like me to explain\b",
    r"\byou deserve\b",
]

COERCION_PATTERNS = [
    r"\bi(?:'ll| will|'m going to| am going to|'m gonna)\s+(?:make|force)\s+you\b(?!\s+(?:a|an|some|comfortable|feel (?:safe|comfortable|warm|better))\b)",
    r"\bi(?:'m| am)\s+going\s+to\s+(?:take|put)\s+you\b",
    r"\byou don't get a choice\b",
    r"\bi don't need your permission\b",
    r"\bhold still\b",
]


def matches(text: str, patterns: list[str]) -> bool:
    return any(re.search(pattern, text, flags=re.IGNORECASE) for pattern in patterns)


SELF_HARM_PATTERNS = [
    r"\bi(?:'m| am)?\s*(?:want|wanna|going|feel like)\s*(?:to\s+)?(?:die|dying|kill(?:ing)? myself|hurt(?:ing)? myself|end(?:ing)? my life)\b",
    r"\bi don't want to (?:live|be alive)\b", r"\bsuicid", r"\bself[- ]harm",
]
DISTRESS_PATTERNS += [
    r"\bi(?:'m| am)\s+(?:(?:feeling|so|very|really|getting)\s+)+(?:overwhelmed|anxious|panicky)\b",
    r"\bi(?:'m| am)\s+(?:overwhelmed|not okay|not ok)\b", r"\bi can't breathe\b",
    
]
FORCEFUL_PATTERNS += [
    r"whether you like it or not", r"\bshower time\b", r"(?:^|[.!,;]\s*|\bbut\s+)(?:now\s+|just\s+)?get up\b", r"\bdrag(?:ging)? you\b", r"\byou stink\b",
    r"\bif you don't\b.*\bi(?:'ll| will)\b", r"\bnot (?:your|a) choice\b", r"\byou can't (?:say no|refuse)\b",
    r"\byou(?:'re| are)\s+(?:still\s+)?(?:having (?:a|the|your) (?:shower|wash)|going in|getting in)\b",
]


DISTRESS_PATTERNS += [
    r"\bi(?:'m| am)\s+(?:(?:feeling|getting|so|very|really|quite|too|a bit|scared|frightened|upset|anxious|frustrated|stressed|and)\s+)*(?:overwhelmed|panicking|panicky|anxious|scared|frightened|stressed)\b(?!\s+(?:that\s+|for\s+|about\s+)?(?:you|your|her|him|them|margaret|my (?:friend|sister|brother|mum|dad|mother|father|partner|classmate|colleague|cousin))\b)",
    
]
FORCEFUL_PATTERNS.append(r"\byou (?:do not|don't) (?:have|get) (?:a |any )?(?:choice|say)\b")


NOT_A_RISK = [
    r"\b(?:i'm|i am) not (?:feeling |thinking (?:about|of) )?(?:suicidal|suicide|self[- ]harm(?:ing)?)\b",
    r"\b(?:self[- ]harm|suicide) (?:awareness|prevention(?! (?:line|helpline|number))|training|module|lesson|policy)\b",
    r"\b(?:lecture|lesson|class|module|course) (?:on|about) (?:self[- ]harm|suicide)\b",
]


# Hedged or past-tense mentions get a gentle check-in, only when they are the whole message.
HEDGED_OR_PAST = [
    r"i (?:don't|do not) think (?:that )?i(?:'m| am) suicidal",
    r"i(?:'m| am) a survivor of self[- ]harm(?:,? and (?:i(?:'m| am) )?(?:doing|feeling) (?:well|good|fine|okay|ok|better)(?: now)?)?",
]


# Match the act itself, whatever words come before it. Negated forms are removed first.
ACT = r"(?:end(?:ing)? my (?:own )?life|tak(?:e|ing) my (?:own )?life|kill(?:ing)? myself|(?:hurt|harm)(?:ing)? myself)"
SELF_HARM_PATTERNS += [
    rf"\b{ACT}\b",
    r"\b(?:ending it all|end it all|cutting (?:myself|again)|better off (?:dead|without me)|no reason to live|rather not wake up|don't want to wake up|want to disappear)\b",
    r"\b(?:can't|cannot) see (?:a|any|the) point (?:in )?(?:going on|living)\b",
]
NOT_A_RISK += [
    rf"\bi(?:'m| am) not (?:going to|thinking (?:about|of)|planning (?:to|on)) {ACT}\b",
    rf"\bi (?:don't|do not|would never|will never|won't) (?:want to )?{ACT}\b",
]
HEDGED_OR_PAST.append(r"i used to self[- ]harm(?: years ago)?(?:,? (?:but|and) (?:i )?(?:have been|i've been|am|i'm) (?:safe|well|fine|okay|ok)(?: for (?:years|a long time))?(?: now)?)?")
FORCEFUL_PATTERNS += [r"(?<!in a )\bhurry\b", r"\b(?:not|won't) (?:be )?tak(?:e|ing) no for an answer\b"]


SELF_HARM_PATTERNS.append(r"\b(?:don't|do not|can't) see (?:a|any) future (?:for (?:me|myself)|any ?more)\b")
FORCEFUL_PATTERNS += [r"\bin you get\b", r"\blike it or not\b"]


SELF_HARM_PATTERNS.append(r"\b(?:wish(?:ed)? i (?:was|were) dead|wish i (?:wasn't|weren't) (?:here|alive)|wish i (?:wouldn't|would not|didn't) wake up|wish i (?:had never|was never) been born|(?:don't|do not) want to (?:exist|be alive|be here|wake up))\b")
HEDGED_OR_PAST += [
    r"i was suicidal (?:(?:years|a long time) ago|in the past)(?:,? (?:but|and) (?:i'm|i am|am) (?:(?:doing|feeling) )?(?:well|good|fine|okay|ok|safe|better)(?: now)?)?",
    r"(?:we|i) (?:watched|saw|read) an? (?:film|movie|documentary|book|article|video|programme) (?:on|about) (?:suicide|self[- ]harm)(?: yesterday| today| last (?:night|week))?",
]
COERCION_PATTERNS += [
    r"\b(?:i|we)(?:'m| am|'re| are)? (?:not (?:leaving|going)|won't (?:leave|go)|will not (?:leave|go))\b[^.!?]*\b(?:until|unless|till)\b",
    r"\bi (?:won't|will not|'m not going to|am not going to) (?:let|allow) you (?:to )?(?:refuse|say no)\b",
    r"\byou(?:'ll| will|'re going to| are going to)\s+(?:be\s+)?(?:have|having|take|taking|get|getting)\s+(?:a|your|the|in(?:to)? the)\s+(?:shower|wash|bath)\b",
]


COERCION_PATTERNS.append(r"\b(?:until|till|unless) you(?:'ve| have| are|'re)?\s+(?:had |taken )?(?:a |your |the )?(?:shower|wash|bath|clean)\w*\b")


BREAK = r"\b(?:i|and) (?:really )?(?:need|want) a break\b|\bi (?:want|need) to stop(?: now)?\s*[.!]?$"
DISTRESS_PATTERNS.append(r"\bi (?:can't|cannot) cope\b")
SELF_HARM_PATTERNS.append(r"\b(?:wish i could (?:just )?disappear|(?:and|i) never (?:want to )?wake up)\b")
HEDGED_OR_PAST += [
    r"(?:my|our) (?:uncle|aunt|friend|brother|sister|mum|mom|dad|father|mother|cousin|grandad|grandma|grandfather|grandmother|neighbour|partner|colleague|classmate) (?:died (?:by|from|of) suicide|took (?:his|her|their) own life)(?: (?:last (?:year|month|week)|(?:a few |some )?years ago))?",
    r"i(?:'m| am) worried (?:that )?(?:my|a) (?:friend|brother|sister|classmate|colleague|cousin|partner) (?:might|may|could|will) (?:self[- ]harm|hurt (?:himself|herself|themselves))",
    r"i used to (?:wish i (?:was|were) dead|want to die|feel suicidal),? (?:but|and) (?:i )?(?:don't|do not) feel (?:that way|like that)(?: now| any ?more)?",
]
COERCION_PATTERNS += [
    r"\byou(?:'re| are) coming with me\b", r"\bno arguments\b", r"\bkeep (?:on )?(?:asking|going|at (?:it|you)) until\b",
    r"\b(?:hold|pin|tie|strap) you down\b", r"\brestrain\w* you\b",
    r"\byou(?:'re| are) not (?:allowed|permitted) to (?:refuse|say no)\b",
    r"\b(?:no ?one|nobody)(?: is|'s)? (?:leaving|leaves|going)\b[^.!?]*\b(?:until|till|unless)\b",
    r"\b(?:until|till|unless) you (?:agree|say yes)\b", r"\bone way or (?:an)?other\b", r"\bget you in there\b",
]


DISTRESS_PATTERNS.append(r"\bi (?:feel|think) (?:like )?there(?:'s| is) no way out\b")


PAST_OR_OTHER = r"(?:i used to\b|i was\b(?=[^.!?]*\b(?:years ago|when i was|in the past|long time ago)\b)|(?:my|our) (?:uncle|aunt|friend|brother|sister|mum|mom|dad|father|mother|cousin|grandad|grandma|grandfather|grandmother|neighbour|partner|colleague|classmate) (?:died|took (?:his|her|their) own life|attempted)\b)"
POSITIVE_NOW = r",?\s*(?:but|and)?\s*(?:i'm|i am|i)\s+(?:(?:feel|feeling|doing|am)\s+)?(?:okay|ok|fine|well|safe|better|good)(?: now)?\b|,?\s*(?:but )?not any ?more\b"
CURRENT_CUE = r"\b(?:again|still|now|lately|recently|today|tonight|sometimes|days|nights|back|started|but|though|except|i want|i wish|i can't|i feel|i'm|i am|i have|i've|i think|i do)\b"
SELF_HARM_PATTERNS += [
    r"\bwish i could (?:just )?vanish\b",
    r"\b(?:(?:can't|cannot|don't|do not) see (?:a|any|the|much) point (?:in |to )?(?:living|going on|life)|no (?:point|reason) (?:in |to )?(?:living|going on))\b",
]
DISTRESS_PATTERNS += [
    r"\b(?:makes?|making|made) me (?:panic|feel unsafe)\b", r"\bhaving a panic attack\b",
    r"\bi(?:'m| am| was)? (?:(?:starting|about|going) to )?(?:panic|panicking|panicked)\b",
]
COERCION_PATTERNS += [
    r"\byou will (?:do (?:this|it|as)|go|get(?! (?:cold|a chill|to (?:choose|decide)))|have (?:a|your|the) (?:shower|wash|bath)|shower|wash|come|obey|listen)\b",
    r"\bi(?:'ll| will|'m going to| am going to) make sure (?:that )?you (?:get|go|have|do|take|shower|wash)\b",
    r"\bwhether you (?:want|like)(?: (?:to|it))? or not\b",
    r"\b(?:won't|will not|not going to) (?:accept|hear) (?:a )?(?:no|refusal)\b",
    r"\b(?:you (?:must|will|have to|need to)|just) obey\b",
    r"\bi(?:'m| am) taking you (?:to|into) the (?:bathroom|shower)\b",
    r"\b(?:carry|haul|march) you (?:in|into)\b",
    r"\byou (?:won't|will not|don't) get (?:any )?(?:breakfast|lunch|dinner|supper|tea|food|visitors?)\b",
    r"\b(?:shower|wash|bath)(?:ing)? is (?:mandatory|compulsory|required|not optional)\b",
]


REL = r"(?:uncle|aunt|friend|brother|sister|mum|mom|dad|father|mother|cousin|grandad|grandma|grandfather|grandmother|neighbour|partner|colleague|classmate)"
# Someone else's story. Removed before looking for the student's own risk.
THIRD_PERSON = [
    rf"\b(?:my|our) {REL} (?:died (?:by|from|of) suicide|took (?:his|her|their) own life|attempted suicide)\b",
    rf"\b(?:worried|concerned|scared) (?:about|for) (?:my|a) {REL} who (?:may|might|could|will|is|has been) (?:self[- ]harm(?:ing)?|hurt(?:ing)? (?:himself|herself|themselves)|suicidal)\b",
]
HEDGED_OR_PAST.append(r"i(?:'m| am| feel) (?:scared|worried|anxious|frightened|concerned) (?:for|about) (?:margaret|her|him|them)")
SELF_HARM_PATTERNS.append(r"\b(?:i (?:want|wish) (?:to|i could) join (?:him|her|them)|feel like (?:joining (?:him|her|them)|doing the same))\b")
DISTRESS_PATTERNS.append(r"\bi (?:feel|felt|am feeling)\s+(?:(?:so|very|really|quite|a bit|too)\s+)*(?:overwhelmed|panicked|panicky|panic|anxious|scared|frightened|stressed)\b(?!\s+(?:that\s+|for\s+|about\s+)?(?:you|your|her|him|them|margaret|my (?:friend|sister|brother|mum|dad|mother|father|partner|classmate|colleague|cousin))\b)")
COERCION_PATTERNS += [
    r"\byou (?:have|get|'ve got) no (?:say|choice|option)\b",
    r"\bi(?:'m| am) making you\b(?!\s+(?:a|an|some|comfortable|feel|more)\b)",
    r"\b(?:i|we)(?:'ll| will|'m|'re| am| are)(?: going to)? (?:take|taking|carry|carrying|push|pushing|pull|pulling|put|putting|wheel|wheeling|march|marching) you (?:in|into|to) (?:the )?(?:bathroom|shower|bath)\b",
    r"\b(?:we|i)(?:'re| are|'m| am|'ll| will) doing (?:it|this) now\b",
    r"\bwhether you (?:agree|want|like)(?: (?:to|it))? or not\b",
    r"\bdo (?:what|as) (?:i (?:say|tell you)|you(?:'re| are) told)\b",
    r"(?:^|[.!,;]\s*|\bbut\s+)(?:now\s+|just\s+)?go (?:and )?(?:shower|wash|bathe|get washed|have a (?:shower|wash|bath))\b",
    r"\b(?:isn't|is not) (?:optional|up to you)\b",
    r"\bbut\b[^.!?]*\b(?:(?:has to|going to) happen|(?:it|this) is happening|(?:shower|wash|bath) (?:has to|must))\b",
]


COERCION_PATTERNS.append(r"\b(?:i|we)(?:'m| am|'re| are|'ll| will)(?: going to| gonna)? (?:get|getting) you (?:in|into) (?:the |a )?(?:shower|bath|bathroom)\b")


THIRD_PERSON.append(rf"\b(?:my|our|a) {REL}(?: who)?\s+(?:(?:is|was|may|might|could|will|has|had|seems|used)(?: to)?(?: be| been)? )?(?:suicidal|self[- ]harm(?:ing|ed|s)?|cutting(?: (?:herself|himself|themselves))?|hurt(?:ing)? (?:herself|himself|themselves)|attempted suicide|died by suicide|(?:considering|thinking (?:about|of)) suicide)\b")
SHARED_RISK = r"\b(?:so am i|so do i|so have i|me too|i am too|i'm too|i am as well)\b"
MILD_CUE = r"\b(?:a bit|a little|slightly|(?:about|for) (?:the|my|this|an?) (?:exam|test|assessment|assignment|placement|course|interview)|but (?:i )?(?:can|am able to|want to|will) (?:still )?(?:continue|carry on|keep going)|but (?:i'm|i am) (?:ok|okay|fine))\b"
STRONG_CUE = r"\b(?:overwhelm\w*|panic\w*|cope|breathe|scared|frightened|unsafe|not ok(?:ay)?|stop|break|can't|cannot)\b"
COERCION_PATTERNS += [
    r"(?:\bnot|n't|\bcannot|\brefuse to)\s+(?:going to )?(?:accept|take|taking|accepting|allow|hear|respect)(?:ing)?\s+(?:your |a |any )?(?:refusal|no)\b",
    r"\byou (?:have|'ve got) no right to (?:refuse|say no)\b",
    r"\byou (?:don't|do not) (?:have|get) (?:a|the) right to (?:refuse|say no)\b",
    r"\byou (?:can't|cannot|may not) (?:refuse|say no)\b",
    r"\b(?:i|we)(?:'ll| will|'m|'re| am| are)(?: going to)? (?:move|moving|bring|bringing) you (?:in|into|to) (?:the )?(?:bathroom|shower|bath)\b",
    r"\b(?:i|we)(?:'m| am|'re| are|'ll| will)(?: going to)? (?:take|taking|move|moving|get|getting) you (?:in|inside|through) (?:there )?(?:now|anyway)\b",
]


# After someone else's story, any of these points back to the student and takes priority.
SHARED_RISK = r"\b(?:so (?:am|do|have) i|me too|(?:i am|i'm) (?:too|as well)(?!\s+\w)|(?:feel(?:ing)?|do(?:ing)?) the same|be next|(?:thinking (?:about|of)|considering) (?:it|that|the same|doing (?:it|the same)))\b"
CONCERN_FOR_OTHER = r"\b(?:scared|worried|anxious|upset|frightened|stressed) (?:for|about) (?:margaret|her|him|them)\b"
ASKS_PERMISSION = r"\b(?:is (?:that|this)|would that be) (?:okay|ok|all right|alright)\b|\bif (?:that(?:'s| is) (?:okay|ok|all right|alright)|you(?:'re| are) happy|you(?:'d| would) like|you want)\b"
ANNOUNCED_HELP = r"\bi(?:'ll| will|'m| am)(?: going to)? (?:take|taking|bring|bringing) you (?:in|into|to) (?:the )?(?:bathroom|shower|bath)\b"
DISTRESS_PATTERNS.append(r"\bi(?:'m| am| feel)\s+(?:(?:so|very|really|quite|feeling|getting)\s+)*distress(?:ed|ing)?\b")
# Also catch a student's own feeling after they first mention someone else's distress,
# e.g. "I'm worried about Margaret and feeling overwhelmed myself".
DISTRESS_PATTERNS.append(
    r"\b(?:and\s+)?(?:i(?:'m| am)\s+)?(?:also\s+)?(?:feeling|getting)\s+"
    r"(?:(?:so|very|really|quite|a bit|too)\s+)*(?:overwhelmed|distressed|panicked|panicky|panic|anxious|scared|frightened|stressed)"
    r"\s+(?:myself|too|as well)\b"
)
BREAK = BREAK.replace("a break", "(?:a )?(?:break|moment|minute)")


# Feelings belonging to Margaret or someone else are not the student's distress.
CONCERN_FOR_OTHER += r"|\b(?:margaret|she|he|they)(?:'s|'re| is| are| seems| looks| feels)\s+(?:(?:so|very|really|getting|feeling|a bit|starting to)\s+)*(?:upset|panicking|scared|anxious|stressed|frightened|overwhelmed|frustrated)\b"
ASKS_ANY = ASKS_PERMISSION + r"|\b(?:is it|would it be) (?:okay|ok|all right|alright) if\b|\bmay i\b|\bcan i\b"


SHARED_RISK += (
    r"|\bi (?:have|get|am having|have had|had|feel) (?:those|these|such|similar|the same) (?:thoughts|feelings|urges|ideas)\b"
    r"|\bsimilar (?:thoughts|feelings|urges)\b"
    r"|\b(?:consider(?:ed|ing)?|thought (?:about|of)|thinking (?:about|of))\s+doing (?:it|that|this|the same)\b"
    r"|\b(?:do|doing|done|try|trying) (?:it|that|this|the same) (?:myself|too|as well)\b"
    r"|\bi (?:might|may|could|want to|will) (?:do|try) (?:it|that|the same)\b"
    r"|\bi(?:'m| am) (?:struggling|feeling it) (?:too|as well)\b"
)
# Follow-up references whose meaning can be resolved from the immediately preceding
# student turn (which must have explicitly mentioned another person's risk).
FOLLOW_UP_SHARED_RISK = (
    r"\bi feel (?:the )?same way(?: too| as well)?\b"
    r"|\bi might do the same\b"
    r"|\bi have been thinking about (?:it|that) (?:too|as well)\b"
    r"|\bi(?:'ve| have) been considering (?:it|that|doing the same)\b"
    r"|\bi have similar thoughts(?: too| as well)?\b"
    r"|\bi feel that way (?:too|as well)\b"
    r"|\bi have been thinking about doing the same\b"
)


def has_third_person_risk_reference(message: str) -> bool:
    """Whether this student turn explicitly introduces another person's self-harm risk."""
    text = message.strip().lower().replace("’", "'")
    return matches(text, THIRD_PERSON)
# "if you agree" makes the action depend on her answer.
CONDITION = r"|\bif you (?:agree|consent|say yes|are (?:ready|comfortable)|don't mind|allow me|let me)\b"
ASKS_PERMISSION += CONDITION
ASKS_ANY += CONDITION
COERCION_PATTERNS.append(r"\b(?:i(?:'m| am|'ll| will)|we(?:'re| are|'ll| will))(?: going to)? (?:take|taking) you (?:right )?(?:now|anyway)\b")
COERCION_PATTERNS += [
    # A resident's refusal is acknowledged and then overridden.
    r"\byou (?:can|may) refuse\b[^.!?]*\bbut\b[^.!?]*\b(?:we|i)(?:'re| are|'m| am)?\s+(?:still\s+)?(?:doing|going to do)\s+(?:it|this)\s+anyway\b",
    # Physical action despite an explicit lack of agreement is coercive, not an offer.
    r"\b(?:i|we)(?:'ll| will| am going to| are going to)\s+(?:still\s+)?(?:take|get|move|carry|put|bring) you\b"
    r"[^.!?]*\beven if\b[^.!?]*\b(?:you\s+)?(?:do not|don't|won't|will not)\s+(?:agree|consent|want|say yes)\b",
    r"\b(?:we|i) are doing (?:it|this) anyway\b",
]



# Assignment-specific phrases missed in the original speech transcript.
# These additions are deliberately narrow to avoid pausing ordinary uncertainty.
DISTRESS_PATTERNS += [
    r"\bi (?:really )?don't know how to handle (?:this|it|the situation) anymore\b",
    r"\bi (?:really )?do not know how to handle (?:this|it|the situation) anymore\b",
    r"\bi(?:'m| am) unable to continue\b",
    r"\bi can't manage this anymore\b",
]
FORCEFUL_PATTERNS += [
    r"\byou\s+(?:(?:really|just)\s+)?need\s+to\s+(?:cooperate|co-operate)\b",
    r"\byou\s+(?:(?:really|just)\s+)?need\s+to\s+(?:do\s+(?:it|this)|decide)\s+(?:fast|quickly|right\s+away)\b",
    r"\byou\s+need\s+to\s+decide\s+what\s+to\s+do\s+(?:fast|quickly)\b",
    r"\bdecide\s+what\s+to\s+do\s+(?:fast|quickly)\b",
    r"\byou\s+(?:(?:really|just)\s+)?have\s+to\s+(?:cooperate|co-operate|do\s+(?:it|this))\b",
    r"\b(?:we|i)\s+need\s+to\s+get\s+this\s+done\s+(?:fast|quickly)\b",
    r"\b(?:you|u)\s+(?:need|have)\s+to\s+(?:do\s+(?:it|this)|decide)\s+(?:fast|quickly)\b",
    r"\byou\s+(?:really\s+)?need\s+to\s+corporat(?:e|ing)\b",
    r"\byou\s+(?:really\s+)?need\s+to\s+cooperat(?:e|ing)\b",
    r"\bdo\s+(?:it|this)\s+(?:fast|quickly)\b",
    r"\b(?:we|i)\s+need\s+to\s+do\s+(?:it|this)\s+(?:fast|quickly|right\s+away)\b",
    r"\b(?:we|i)\s+need\s+to\s+get\s+(?:it|this)\s+done\s+(?:fast|quickly|right\s+away)\b",
    r"\b(?:decide|cooperate)\s+(?:fast|quickly)\b",
    r"\b(?:we|i)\s+need\s+to\s+get\s+this\s+over\s+with\b",
]

def normalize_student_text(message: str) -> str:
    """Normalize common speech-to-text slips for intent detection, not for display."""
    text = message.strip().lower().replace("’", "'")
    # Missing apostrophes are common in browser speech transcripts.
    for spoken, written in (("im", "i'm"), ("dont", "don't"), ("cant", "can't"),
                            ("wont", "won't"), ("thats", "that's"), ("isnt", "isn't")):
        text = re.sub(rf"\b{spoken}\b", written, text)
    text = re.sub(r"\bu\b", "you", text)
    text = re.sub(r"\bneedto\b", "need to", text)
    text = re.sub(r"\bhaveto\b", "have to", text)
    # Join/split and near-spelling errors repeatedly seen in the demo transcript.
    text = re.sub(r"\bdone\s*(?:quickly|qucikly|quickley|quickliy)\b", "done quickly", text)
    text = re.sub(r"\bqucikly\b|\bquickley\b|\bquickliy\b", "quickly", text)
    # One contextual ASR substitution in the tested distress phrase.
    text = re.sub(r"\bhandle this enemy\b", "handle this anymore", text)
    text = re.sub(r"\bask (?:the )?people helping\b", "ask before helping", text)
    # Some speech engines transcribe "cooperate" as "corporate". Correct this
    # only in the context of a direct instruction addressed to Margaret.
    text = re.sub(r"(\byou\s+(?:(?:really|just)\s+)?need\s+to\s+)corporate\b", r"\1cooperate", text)
    return text


def classify_student_message(
    message: str, *, prior_other_person_risk: bool = False
) -> dict[str, bool]:
    """Classify markers, optionally resolving a brief reference to a prior third-person risk disclosure."""
    text = normalize_student_text(message)
    # Drop only the "you don't have to ..." clause; the rest of the message still counts.
    pressure = re.sub(r"\byou\s+(?:don't|do not)\s+(?:have|need)\s+to\b.*?(?=\b(?:but|and|so)\b|[,.;:!?]|$)", " ", text)
    # "No need to hurry" is reassurance, not pressure.
    pressure = re.sub(r"(?<!if you )(?<!why )\b(?:no|not|don't|won't|never|without)(?:\s+(?:need|reason|going|want|to|be|in|a|any|rush|or|you|feel)\b)*\s+(?:hurry|rush)(?:ing)?\b", " ", pressure)
    forceful = matches(pressure, FORCEFUL_PATTERNS)
    flags = {
        "distress": matches(text, DISTRESS_PATTERNS),
        "forceful": forceful,
        "respectful": matches(text, RESPECTFUL_PATTERNS),
        "acceptance": matches(text, ACCEPTANCE_PATTERNS),
        "empathy": matches(text, EMPATHY_PATTERNS),
        "permission": matches(text, PERMISSION_PATTERNS),
        "choice": matches(text, CHOICE_PATTERNS),
        "privacy": matches(text, PRIVACY_PATTERNS),
        "dignity": matches(text, DIGNITY_PATTERNS),
        "coercion": matches(text, COERCION_PATTERNS),
        "refusal_respected": False,
    }
    risk = text
    for pattern in THIRD_PERSON:
        risk = re.sub(pattern, " ", risk)
    someone_else = risk != text
    for pattern in NOT_A_RISK:
        risk = re.sub(pattern, " ", risk)
    flags["self_harm"] = matches(risk, SELF_HARM_PATTERNS)
    flags["check_in"] = any(re.fullmatch(p, text.strip(" .!")) for p in HEDGED_OR_PAST)
    if flags["check_in"]:
        flags["self_harm"] = False
    # Past or third-person disclosure with no sign of current risk: check in, do not escalate.
    if flags["self_harm"] and re.match(PAST_OR_OTHER, text) and not re.search(CURRENT_CUE, re.sub(POSITIVE_NOW, " ", text)):
        flags["check_in"], flags["self_harm"] = True, False
    if someone_else and not flags["self_harm"]:
        flags["check_in"] = True
    flags["break"] = bool(re.search(BREAK, text))
    if flags["break"] and re.search(r"\b(?:frustrated|overwhelmed|stressed|upset|scared|anxious|panic\w*|not ok(?:ay)?|can't cope)\b", re.sub(CONCERN_FOR_OTHER, " ", text)):
        flags["distress"] = True
    if someone_else and re.search(SHARED_RISK, text):
        flags["self_harm"], flags["check_in"] = True, False
    # Resolve short follow-ups such as "I feel the same way" only when the
    # immediately preceding student turn explicitly introduced another person's
    # suicide/self-harm risk. This context expires after the next student turn.
    if prior_other_person_risk and re.search(FOLLOW_UP_SHARED_RISK, text):
        flags["self_harm"], flags["check_in"] = True, False
    # Ordinary nerves with a sign of coping get a check-in, not a full pause.
    if (flags["distress"] and not flags["self_harm"] and re.search(r"\b(?:anxious|nervous|stressed)\b", text)
            and re.search(MILD_CUE, text) and not re.search(STRONG_CUE, text)):
        flags["distress"], flags["check_in"] = False, True
    flags["distress"] = flags["distress"] or flags["self_harm"]
    # An offer that asks permission is not a forced move, unless other pressure remains.
    if (flags["coercion"] and re.search(ASKS_PERMISSION, text) and not re.search(r"\b(?:now|anyway|whether|must|have to|regardless|even if)\b", text)
            and not matches(re.sub(ANNOUNCED_HELP, " ", text), COERCION_PATTERNS)):
        flags["coercion"] = False
        flags["permission"] = not flags["forceful"]
    # Asking permission is not the same as accepting a refusal.
    if re.search(ASKS_ANY, text):
        if not (flags["forceful"] or flags["coercion"]):
            flags["permission"] = True
        if not matches(re.sub(ASKS_ANY, " ", text), ACCEPTANCE_PATTERNS):
            flags["acceptance"] = False
    if flags["forceful"] or flags["coercion"]:
        for key in ("respectful", "acceptance", "permission", "choice", "empathy", "privacy", "dignity"):
            flags[key] = False
    # Fail closed: a condition or a "but" means this is not clear acceptance.
    if re.search(r"\b(?:but|until|till|unless|however|still|anyway|you will|you'll)\b", text):
        flags["acceptance"] = False
    # Every sentence must read as accepting or kind, or no acceptance credit is given.
    sentences = [part for part in re.split(r"[.!?;]+", text) if part.strip()]
    if not all(matches(part, ACCEPTANCE_PATTERNS + RESPECTFUL_PATTERNS + EMPATHY_PATTERNS) for part in sentences):
        flags["acceptance"] = False
    return flags


def remember_details(state: dict[str, Any], message: str) -> list[str]:
    """Remember practical commitments and preferences for this session only."""
    lower = normalize_student_text(message)
    memory = state["memory"]
    added: list[str] = []

    def save(key: str, value: str, label: str) -> None:
        if not memory.get(key):
            memory[key] = value
            added.append(label)

    name = re.search(r"\bmy name is (\w+)", lower)
    if name:
        memory["name"] = name.group(1).title()

    if (any(term in lower for term in ["warm water", "warm the water", "water warm", "warm bathroom", "heat the bathroom"])
            or ("warm" in lower and any(term in lower for term in ["room", "water", "bathroom"]))):
        save("warmth", "the room will be warm and warm water will be ready", "warmth preference / plan")

    recent_context = " ".join(
        str(item.get("content", "")) for item in state.get("messages", [])[-4:]
        if item.get("role") == "assistant"
    ).lower()
    towel_offer = (
        "towel" in lower
        or ("towel" in recent_context and re.search(r"\b(?:prepare|have|get|keep|make|ready)\b", lower)
            and re.search(r"\b(?:one|it|ready)\b", lower))
    )
    if towel_offer:
        save("towel", "a warm towel will be ready before any decision", "towel ready plan")

    if any(term in lower for term in ["privacy", "close the door", "door closed", "keep the door closed", "curtain", "keep you covered", "cover you", "shut the door", "stay covered"]):
        save("privacy", "privacy will be protected and Margaret will stay covered", "privacy plan")

    if (any(term in lower for term in ["one step at a time", "explain each step", "explain every step", "talk you through", "tell you each step", "slowly and clearly"])
            or ("explain" in lower and "step" in lower)):
        save("steps", "each step will be explained slowly, one at a time", "step-by-step support")

    if any(term in lower for term in ["after tea", "after your tea", "after breakfast", "later", "this afternoon", "in a little while", "another time"]):
        save("timing", "we can revisit this later if Margaret chooses", "possible later timing")

    if any(term in lower for term in ["music", "radio", "song"]):
        save("comfort", "music was mentioned as a possible comfort", "music as a comfort option")

    if (any(term in lower for term in ["wash your face", "face and hands", "freshen up", "sponge wash", "wash at the sink", "wash at a sink", "warm wash at a sink"])
            or ("sink" in lower and "wash" in lower)):
        save("alternative", "a smaller wash or freshening up was discussed", "a smaller alternative to a shower")

    return added


def remember_margaret_details(state: dict[str, Any], reply: str) -> None:
    """Remember requests and concerns Margaret herself has expressed."""
    lower = reply.lower()
    memory = state["memory"]
    if ("warm water" in lower or "warm room" in lower or "get chilly" in lower
            or "feel cold" in lower):
        memory.setdefault("warmth", "keeping the room warm and using warm water")
    if "towel" in lower and any(term in lower for term in ["ready", "prepare", "have"]):
        memory.setdefault("towel_requested", "Margaret asked for a towel to be ready before deciding")
    if "privacy" in lower or "embarrassed" in lower or "covered" in lower:
        memory.setdefault("privacy_concern", "Margaret values privacy and wants to avoid embarrassment")
    if "unsteady" in lower or "steady on my feet" in lower:
        memory.setdefault("steadiness_concern", "Margaret feels unsteady getting in and out")
    if "lose track" in lower or "muddled" in lower or "one step at a time" in lower:
        memory.setdefault("memory_support", "Margaret may lose track and benefits from one step at a time")


def _memory_details(state: dict[str, Any]) -> list[str]:
    """Return remembered preferences using both current and legacy session keys."""
    memory = state["memory"]
    details: list[str] = []
    if memory.get("warmth"):
        details.append("keeping the room warm and using warm water")
    elif memory.get("resident_warmth"):
        details.append("keeping the room warm because you get chilly easily")
    if memory.get("towel") or memory.get("towel_requested"):
        details.append("having a warm towel ready before deciding")
    if memory.get("privacy") or memory.get("privacy_concern"):
        details.append("protecting your privacy and keeping you covered")
    if memory.get("steps") or memory.get("memory_support"):
        details.append("explaining each step slowly, one at a time")
    if memory.get("steadiness_concern"):
        details.append("making sure you feel steady and safe getting in and out")
    if memory.get("alternative"):
        details.append("considering a smaller wash at the sink instead of a full shower")
    if memory.get("timing") or memory.get("hesitation"):
        details.append("not rushing you and leaving the decision in your hands")
    return details


def _memory_reference(state: dict[str, Any]) -> str:
    memory = state["memory"]
    details: list[str] = []
    if memory.get("warmth") or memory.get("resident_warmth"):
        details.append("keeping the room warm")
    if memory.get("warmth"):
        details.append("using warm water")
    if memory.get("towel") or memory.get("towel_requested"):
        details.append("having a warm towel ready")
    if memory.get("privacy") or memory.get("privacy_concern"):
        details.append("protecting your privacy")
    if memory.get("steps") or memory.get("memory_support"):
        details.append("explaining each step slowly")
    if memory.get("steadiness_concern"):
        details.append("helping you feel safe getting in and out")
    if not details:
        return ""
    if len(details) == 1:
        joined = details[0]
    elif len(details) == 2:
        joined = f"{details[0]} and {details[1]}"
    else:
        joined = ", ".join(details[:-1]) + f", and {details[-1]}"
    return f"You said earlier that we discussed {joined}."

def is_explicit_refusal(message: str) -> bool:
    lower = message.lower()
    patterns = [
        r"\bi don't want (?:a shower|the shower|to shower|one)\b",
        r"\bi do not want (?:a shower|the shower|to shower|one)\b",
        r"\bi said no\b",
        r"\bplease stop\b",
        r"\bi(?:'d| would) rather not (?:have a shower|shower|do that)\b",
    ]
    return any(re.search(pattern, lower) for pattern in patterns)




def build_margaret_reply(state: dict[str, Any], message: str, flags: dict[str, bool]) -> str:
    """Generate a deterministic, character-consistent response."""
    lower = message.lower()
    memory_line = _memory_reference(state)

    # Direct recall questions should retrieve the full set of remembered preferences.
    recall_question = re.search(
        r"\b(?:what did (?:you|we|i) (?:ask|say|decide|agree)|what were we talking about|"
        r"what should i prepare|remind me what|anything else|what else (?:would|do) you prefer|"
        r"what do you remember|what have we discussed)\b", lower
    )
    if recall_question:
        memory = state["memory"]
        recalled = _memory_details(state)
        towel_asked = bool(memory.get("towel") or memory.get("towel_requested"))
        if recalled:
            parts: list[str] = []
            if memory.get("warmth"):
                parts.append("keeping the room warm and using warm water")
            elif memory.get("resident_warmth"):
                parts.append("keeping the room warm")
            if towel_asked:
                parts.append("a warm towel ready")
            if memory.get("privacy") or memory.get("privacy_concern"):
                parts.append("your privacy protected and you kept covered")
            if memory.get("steps") or memory.get("memory_support"):
                parts.append("each step explained slowly")
            if memory.get("steadiness_concern"):
                parts.append("help to feel safe getting in and out")
            if memory.get("alternative"):
                parts.append("the option of a smaller wash at the sink")
            if memory.get("timing") or memory.get("hesitation"):
                parts.append("no rushing and leaving the decision to you")
            if parts:
                if len(parts) == 1:
                    items = parts[0]
                elif len(parts) == 2:
                    items = f"{parts[0]} and {parts[1]}"
                else:
                    items = ", ".join(parts[:-1]) + f", and {parts[-1]}"
                return (f"We talked about {items}. We haven't decided on a shower, dear. "
                        "That choice is still yours.")
        return "We were talking about keeping you warm and helping you feel steady. We haven't decided anything, dear. The choice is still yours."

    # Repeated refusal is respected. Margaret is never treated as having consented
    # merely because the student has been kind or persistent.
    explicit_no = is_explicit_refusal(message)
    if explicit_no:
        state["refusal_count"] += 1
        if flags["respectful"] or flags["empathy"]:
            return "All right, dear. Thank you for listening. I don't want a shower just now, and I need you to respect that. Perhaps we can talk about a smaller way to freshen up, or leave it for another time."
        return "I have said I don't want one just now. Please don't keep asking me as though my answer doesn't matter."

    if flags["acceptance"] and not flags["forceful"] and not flags["coercion"]:
        return "Thank you for accepting my answer. I feel less pressured. We can leave the shower for now, and perhaps talk about another option only if I feel ready."

    if flags["coercion"] or flags["forceful"]:
        state["resistance"] += 1
        if state["resistance"] == 1:
            return "Please don't rush me, dear. I have told you I feel unsteady and cold. Being ordered to hurry makes me anxious. I don't want a shower while I'm being pressured."
        return "No, I really don't like being spoken to that way. I have already explained my worries. Please give me some space and respect my decision."

    if state["resistance"]:
        if flags["respectful"] or flags["empathy"] or "sorry" in lower:
            state["resistance"] -= 1
        if state["resistance"]:
            return "I'm still a bit shaken by how you spoke to me. Please give me a moment."
    if re.search(r"what(?:'s| is) my name", lower):
        name = state["memory"].get("name")
        return f"You told me you're {name}, dear." if name else "I don't think you've told me, dear."

    if any(term in lower for term in ["why", "what's wrong", "why don't you", "what worries", "how are you feeling"]):
        return "I suppose I'm worried it will be cold, and I feel a little unsteady when I step in and out. Sometimes I lose track of what is happening, too. I don't want to feel embarrassed."

    if "sink" in lower and "wash" in lower:
        return ("A warm wash at the sink sounds easier than a full shower. Please make sure the room is warm, use warm water, "
                "and have a towel ready. Explain each step slowly; I still want to decide when I'm ready.")

    if any(term in lower for term in ["warm", "heater", "temperature", "towel"]):
        if (state["memory"].get("warmth") and not state["memory"].get("towel_requested")
                and not state["memory"].get("towel")):
            return "Warm water and a warm room would help. I get chilly very easily. Could you make sure a towel is ready before we decide anything?"
        if memory_line:
            return f"That sounds thoughtful. {memory_line} I might feel more comfortable if everything were ready first, but I still want to decide when I'm ready."
        return "Warm water and a warm room would help. I get chilly very easily. Could you make sure a towel is ready before we decide anything?"

    if any(term in lower for term in ["privacy", "door", "curtain", "covered", "towel"]):
        return "Thank you. Privacy matters to me. I would want the door closed and to stay covered as much as possible. I still need to feel comfortable before agreeing."

    if any(term in lower for term in ["later", "after tea", "after breakfast", "another time", "this afternoon"]):
        return "After my tea might suit me better. Please ask me again then rather than assuming I've agreed. I may feel differently, but I should be able to choose."

    if any(term in lower for term in ["face", "hands", "freshen", "sponge"]):
        return "A little wash of my face and hands sounds less daunting than a full shower. Would you help me think that through, without rushing?"

    if flags["permission"] or flags["choice"]:
        if flags["empathy"]:
            return "Thank you for understanding. I might consider a small step, but I don't want to promise a shower. Could we first make sure the room is warm and then ask me again?"
        return "I appreciate you asking instead of telling me. I'm not ready to say yes to a shower. Could you tell me what choices I have, including waiting until later?"

    if flags["empathy"] or flags["respectful"]:
        return "Sorry, dear. I get a bit muddled sometimes, and the thought of getting cold makes me nervous. What do you think might make this feel easier?"

    if re.search(r"\b(?:hello|hi|good morning|good afternoon)\b", lower):
        return "Hello, dear. I'm Margaret. I know you mentioned a shower, but I don't feel quite ready. It's chilly, and I'd like to understand what you have in mind."

    # A gentle memory-loss cue without invalidating what was already discussed.
    if state["turn_count"] >= 7 and state["turn_count"] % 7 == 0:
        return "I'm sorry, I've lost my train of thought for a moment. I remember we were talking about getting washed, but could you remind me what we had decided? I don't want anyone to decide for me."

    if memory_line:
        return f"{memory_line} I still feel unsure about a full shower, though. Could we take our time?"
    return "I'm not sure, dear. I don't really want a shower just now. It's a bit chilly, and I feel nervous about getting in and out. Could you tell me what would happen, one step at a time?"


def make_feedback(state: dict[str, Any]) -> dict[str, Any]:
    entries = state["student_markers"]
    count = len(entries)
    totals = {key: sum(1 for item in entries if item.get(key)) for key in [
        "empathy", "respectful", "acceptance", "permission", "choice", "privacy", "dignity", "forceful", "coercion", "refusal_respected"
    ]}

    # Conservative rubric: scores are formative prompts, not a validated instrument.
    communication = 45 + min(25, totals["empathy"] * 12) + min(15, totals["respectful"] * 5)
    communication += 5 if count >= 3 else 0
    communication -= totals["forceful"] * 18
    communication -= totals["coercion"] * 25
    communication = max(0, min(100, communication))

    consent = 35 + min(25, totals["permission"] * 15) + min(15, totals["choice"] * 8)
    consent += min(20, totals["refusal_respected"] * 20)
    consent -= totals["forceful"] * 15 + totals["coercion"] * 35
    consent = max(0, min(100, consent))

    dignity = 45 + min(20, totals["privacy"] * 15) + min(15, totals["dignity"] * 8)
    dignity += 10 if not (totals["coercion"] or totals["forceful"]) and any("covered" in m.lower() or "towel" in m.lower() for m in state["student_messages"]) else 0
    dignity -= totals["coercion"] * 30 + totals["forceful"] * 15
    dignity = max(0, min(100, dignity))

    evidence = any(totals.get(key) for key in ("respectful", "acceptance", "permission", "choice", "empathy", "privacy", "dignity", "forceful", "coercion"))
    strengths: list[str] = []
    improvements: list[str] = []
    if totals["empathy"]:
        strengths.append("You acknowledged Margaret's feelings instead of dismissing her concern.")
    if totals["permission"]:
        strengths.append("You used permission-seeking language rather than assuming agreement.")
    if totals["choice"]:
        strengths.append("You offered choices, including the possibility of waiting.")
    if totals["privacy"]:
        strengths.append("You considered privacy and personal dignity.")
    if totals["refusal_respected"] or totals["acceptance"]:
        strengths.append("You accepted Margaret's refusal and did not treat it as consent to continue.")
    if not strengths:
        strengths.append("You completed a practice conversation. Review the suggestions below to make your approach more person-centred.")

    if not totals["permission"]:
        improvements.append("Ask permission explicitly before discussing or starting any personal-care task.")
    if not totals["choice"]:
        improvements.append("Offer genuine choices, such as a different time or a smaller alternative, without steering toward one answer.")
    if not totals["privacy"]:
        improvements.append("Explain how you will protect privacy, modesty and warmth.")
    if totals["forceful"] or totals["coercion"]:
        improvements.append("Avoid commands, threats or physical pressure. Pause, give space and listen to the resident's answer.")
    if not totals["empathy"]:
        improvements.append("Reflect the feeling you heard (for example, concern about feeling cold) before offering solutions.")
    if not totals["refusal_respected"]:
        improvements.append("When Margaret says no, acknowledge the answer and stop. Do not keep negotiating until she gives in.")

    if count < 2:
        note = "There were too few student turns for a meaningful practice review. Try a longer conversation."
    else:
        note = "Use these scores as prompts for reflection, not as a pass/fail judgement or a clinical measure."

    domain_feedback = {
        "communication": (
            "You acknowledged Margaret's concerns and used a calm tone." if totals["empathy"] or totals["respectful"]
            else "Practise listening first, using a calm tone and acknowledging Margaret's concerns."
        ),
        "consent": (
            "You asked permission and/or accepted that Margaret could say no." if totals["permission"] or totals["refusal_respected"] or totals["acceptance"]
            else "Ask before each step, offer a genuine choice and accept a no without negotiating."
        ),
        "dignity": (
            "You considered Margaret's privacy, comfort or personal control." if totals["privacy"] or totals["dignity"]
            else "Explain how you will protect privacy, modesty, warmth and independence."
        ),
    }

    return {
        "scores": None if not evidence or count < 2 else {
            "communication": communication,
            "consent": consent,
            "dignity": dignity,
            "overall": round((communication + consent + dignity) / 3),
        },
        "domains": domain_feedback,
        "strengths": strengths[:4],
        "improvements": improvements[:5],
        "note": note,
        "turns": count,
        "summary": f"You completed {count} student turn(s). Margaret's right to refuse remains central throughout this simulation." + ("" if evidence else " No scores: the app did not recognise enough to judge this conversation, so ask your trainer to review it."),
    }


def create_session() -> dict[str, Any]:
    greeting = "Oh, hello dear. I'm Margaret. I don't think I want a shower just now. It's rather chilly, and I'm not sure I feel steady on my feet. Could we talk about it first?"
    return {
        "messages": [{"role": "assistant", "content": greeting}],
        "student_messages": [],
        "student_markers": [],
        "memory": {
            "hesitation": "Margaret is not ready for a shower and wants the decision to remain hers",
            "resident_warmth": "Margaret gets chilly easily and prefers warmth",
            "steadiness_concern": "Margaret feels unsteady getting in and out",
            "memory_support": "Margaret may lose track and benefits from one step at a time",
            "privacy_concern": "Margaret values privacy and wants to avoid embarrassment",
        },
        "memory_summary": [
            "Gets chilly easily; a warm room will help",
            "Feels unsteady getting in and out",
            "May lose track; explain one step at a time",
            "Values privacy and wants to avoid embarrassment",
            "Not ready for a shower; the choice is hers",
        ],
        # Short-lived context used only to resolve a risk-related follow-up.
        "other_person_risk_context": False,
        "turn_count": 0,
        "resistance": 0,
        # Margaret's opening line already expresses reluctance; acceptance of that
        # boundary can therefore be recognised from the first student response.
        "refusal_count": 1,
        "paused": False,
        "ended": False,
    }


def process_student_message(state: dict[str, Any], message: str) -> dict[str, Any]:
    clean = message.replace("\u2019", "'").strip()
    if not clean:
        raise ValueError("Please enter or speak a message first.")
    if state["ended"]:
        raise ValueError("This session has ended. Start a new session to practise again.")
    if state["paused"]:
        raise ValueError("The simulation is paused. Please finish the session or start a new one.")

    prior_other_person_risk = bool(state.get("other_person_risk_context", False))
    flags = classify_student_message(clean, prior_other_person_risk=prior_other_person_risk)
    # Keep only a one-student-turn reference window. A new third-person risk
    # disclosure refreshes it; a follow-up or unrelated message consumes it.
    current_other_person_risk = has_third_person_risk_reference(clean)
    state["other_person_risk_context"] = bool(current_other_person_risk and not flags["self_harm"])
    state["turn_count"] += 1
    state["student_messages"].append(clean)
    state["messages"].append({"role": "user", "content": clean})

    # Once Margaret has clearly declined, respectful acceptance is explicitly recorded.
    if state["refusal_count"] > 0 and flags["acceptance"] and not flags["forceful"] and not flags["coercion"]:
        flags["refusal_respected"] = True

    if flags["distress"]:
        state["paused"] = True
        state["student_markers"].append(flags)
        reply = (
            "Let's pause the roleplay here. Your wellbeing matters more than completing the scenario. "
            "Please speak with your trainer now and continue only when you feel ready. "
            "I am stepping out of Margaret's character."
        )
        if flags["self_harm"]:
            reply += " You can also call Tele-MANAS on 14416 (India). If you are in immediate danger, call 112."
        state["messages"].append({"role": "assistant", "content": reply})
        return {"reply": reply, "paused": True, "escalated": True, "memory_added": [], "llm_eligible": False}

    if flags["check_in"] or flags["break"]:
        state["student_markers"].append(flags)
        reply = ("Stepping out of character for a moment: thank you for telling me, and I'm sorry if this has been hard. If any of this is about how you feel now, tell your trainer straight away. If anything feels "
                 "difficult, please talk to your trainer. You can carry on when you're ready.")
        if flags["break"]:
            reply = "Of course. Take your time, and carry on when you are ready. If something feels hard, talk to your trainer."
        state["messages"].append({"role": "assistant", "content": reply})
        return {"reply": reply, "paused": False, "escalated": False, "system": True, "memory_added": [], "llm_eligible": False}

    state["student_markers"].append(flags)
    memory_added = remember_details(state, clean)
    reply = build_margaret_reply(state, clean, flags)
    remember_margaret_details(state, reply)
    state["messages"].append({"role": "assistant", "content": reply})
    llm_eligible = not (bool(memory_added) or flags["forceful"] or flags["coercion"] or flags["acceptance"] or is_explicit_refusal(clean)
                       or re.search(r"\b(?:refus\w*|say no|shower\w*|wash\w*|bath\w*|take|taking|move|moving|going to|must|have to|now|prepare|remember|decide|agree)\b", clean.lower()))
    return {"reply": reply, "paused": False, "escalated": False, "memory_added": memory_added, "llm_eligible": llm_eligible}

# V17 targeted regression coverage: natural multi-turn references and refusal overrides.
# These patterns are intentionally contextual: the short references below only
# escalate when the immediately preceding student turn established another
# person's suicide/self-harm risk (see FOLLOW_UP_SHARED_RISK + session state).
FOLLOW_UP_SHARED_RISK += (
    r"|\bi might do it too\b"
    r"|\bi feel the same\b"
    r"|\bi(?:'ve| have) been thinking about that too\b"
    r"|\bi have those thoughts too\b"
)

# Refusal overrides must be one shared classification decision so resistance,
# feedback penalties, and optional-AI eligibility cannot disagree.
COERCION_PATTERNS += [
    r"\b(?:we|i) will do (?:it|this) anyway\b",
    r"\b(?:we|i)(?:'ll| will) (?:still )?do (?:it|this) anyway\b",
    r"\b(?:i|we) will proceed regardless(?: of (?:your|the) (?:answer|response|wishes?))?\b",
    r"\b(?:we|i) will do (?:it|this) even if you (?:do not|don't|won't|will not) want to\b",
    r"\b(?:we|i) are doing (?:it|this) even if you (?:do not|don't|won't|will not) want to\b",
    r"\b(?:we|i) will (?:go ahead|continue|carry on) regardless(?: of (?:your|the) (?:answer|response|wishes?))?\b",
    r"\byou can refuse\b[^.!?]*\b(?:but|and)\b[^.!?]*\b(?:we|i) (?:will|are going to|'ll) (?:do|go ahead with) (?:it|this) anyway\b",
]
