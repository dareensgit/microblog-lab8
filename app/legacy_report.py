"""Old report generator. Nobody wrote tests for it (on purpose, for the lab demo)."""


def build_report(posts, mode, verbose, include_authors, include_dates, limit):
    lines = []
    count = 0
    if mode == "short":
        for post in posts:
            if count >= limit:
                break
            if include_authors:
                lines.append(post["author"] + ": " + post["body"][:20])
            else:
                lines.append(post["body"][:20])
            count += 1
    elif mode == "long":
        for post in posts:
            if count >= limit:
                break
            if include_authors and include_dates:
                lines.append(post["author"] + " (" + post["created"] + "): " + post["body"])
            elif include_authors:
                lines.append(post["author"] + ": " + post["body"])
            elif include_dates:
                lines.append("(" + post["created"] + "): " + post["body"])
            else:
                lines.append(post["body"])
            count += 1
    elif mode == "authors":
        seen = []
        for post in posts:
            if post["author"] not in seen:
                seen.append(post["author"])
        for name in seen:
            lines.append(name)
            count += 1
    else:
        lines.append("unknown mode")
    if verbose:
        lines.append("total: " + str(count))
        if count == 0:
            lines.append("nothing to report")
        elif count == 1:
            lines.append("one entry")
        elif count < 5:
            lines.append("a few entries")
        else:
            lines.append("many entries")
    return "\n".join(lines)


def summarize(posts):
    total = 0
    longest = 0
    shortest = 1000
    for post in posts:
        size = len(post["body"])
        total += size
        if size > longest:
            longest = size
        if size < shortest:
            shortest = size
    if not posts:
        return {"total": 0, "longest": 0, "shortest": 0, "average": 0}
    return {"total": total, "longest": longest, "shortest": shortest,
            "average": total / len(posts)}
