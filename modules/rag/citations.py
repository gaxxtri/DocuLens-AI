def format_citations(results: list[dict]) -> str:
    if not results:
        return "No supporting sources retrieved."
    lines = ["Sources:"]
    for index, item in enumerate(results, start=1):
        metadata = item["metadata"]
        lines.append(
            f"[{index}] {metadata.get('document', 'Unknown')} "
            f"(page {metadata.get('page', '?')}), score={item['score']:.3f}"
        )
        lines.append(item["text"][:500])
    return "\n".join(lines)
