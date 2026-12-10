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


def prose_only(text):
    # ``` se text tukde hota hai: even index = normal text, odd index = code block
    parts = text.split("```")
    prose = ""
    for index in range(len(parts)):
        if index % 2 == 0:
            prose = prose + parts[index] + "\n"
    return prose


def find_cited(text, count):
    # Normal text mein kaun se numbers (1..count) cite hue
    prose = prose_only(text)
    cited = []
    for number in range(1, count + 1):
        if "[" + str(number) + "]" in prose:
            cited.append(number)
    return cited


def strip_invalid(text, count):
    # count se bade numbers jaali hain: normal text se hatao, code block ko mat chhedo
    parts = text.split("```")
    for index in range(len(parts)):
        if index % 2 == 0:
            for number in range(count + 1, count + 21):
                parts[index] = parts[index].replace("[" + str(number) + "]", "")
    return "```".join(parts)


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
