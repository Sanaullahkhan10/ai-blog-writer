# citations.py - hawale (citations) ke helper functions


def format_evidence(evidence):
    # Sources ko numbered text mein badlo: [1], [2], ...
    lines = []
    number = 1
    for item in evidence:
        date_text = item.published_at or "date unknown"
        source_text = item.source or "unknown source"
        lines.append("[" + str(number) + "] " + item.title + " (" + source_text + ", " + date_text + ")")
        lines.append("    " + item.snippet)
        lines.append("    " + item.url)
        number = number + 1
    return "\n".join(lines)


def map_prose(text, func):
    # Fenced code (```) aur inline code (`) ko chhod kar baaki text par func chalata hai
    fenced_parts = text.split("```")
    for i in range(len(fenced_parts)):
        if i % 2 == 0:
            inline_parts = fenced_parts[i].split("`")
            for j in range(len(inline_parts)):
                if j % 2 == 0:
                    inline_parts[j] = func(inline_parts[j])
            fenced_parts[i] = "`".join(inline_parts)
    return "```".join(fenced_parts)


def prose_only(text):
    # Sirf normal text (code ke bina), tukde newline se jude
    collected = []

    def collect(piece):
        collected.append(piece)
        return piece

    map_prose(text, collect)
    return "\n".join(collected)


def find_cited(text, count):
    # Normal text mein kaun se numbers (1..count) cite hue
    prose = prose_only(text)
    cited = []
    for number in range(1, count + 1):
        if "[" + str(number) + "]" in prose:
            cited.append(number)
    return cited


def strip_invalid(text, count):
    # count se bade numbers jaali hain: sirf normal text se hatao, code ko mat chhedo
    def clean(piece):
        for number in range(count + 1, count + 21):
            piece = piece.replace("[" + str(number) + "]", "")
        return piece

    return map_prose(text, clean)


def build_references(text, evidence):
    # Sirf jo sources cite hue unki References list
    cited = find_cited(text, len(evidence))
    if len(cited) == 0:
        return ""
    lines = ["## References", ""]
    for number in cited:
        item = evidence[number - 1]
        safe_title = item.title.replace("[", "(").replace("]", ")")
        lines.append("[" + str(number) + "] [" + safe_title + "](" + item.url + ")")
        lines.append("")
    return "\n".join(lines)
