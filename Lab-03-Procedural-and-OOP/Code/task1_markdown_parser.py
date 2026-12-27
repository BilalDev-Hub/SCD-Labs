def parse_markdown_headers(text):
    """
    Convert markdown headers to ASCII formatting using character-level parsing.
    """
    # Implementation space
    result = []
    i = 0
    text_length = len(text)
    while i < text_length:
        ch = text[i]
        # State 1: normal text copying
        if ch != '#':
            result.append(ch)
            i += 1
            continue
        # State 2: potential header start (# detected) -> count header level
        level = 0
        j = i
        while j < text_length and text[j] == '#':
            level += 1
            j += 1
        # Not a valid formatted header: level 3+, or no space after the #'s
        # -> copy the '#' characters unchanged
        if level > 2 or j >= text_length or text[j] != ' ':
            while i < j:
                result.append(text[i])
                i += 1
            continue
        # State 3: header text extraction (skip the space, read to end of line)
        j += 1
        header_chars = []
        while j < text_length and text[j] != '\n':
            header_chars.append(text[j])
            j += 1
        # State 4: output generation
        if level == 1:
            # Manual uppercase (a-z -> A-Z) using only basic character math
            for c in header_chars:
                if 'a' <= c <= 'z':
                    result.append(chr(ord(c) - 32))
                else:
                    result.append(c)
            underline_char = '='
        else:  # level == 2
            for c in header_chars:
                result.append(c)
            underline_char = '-'
        # Underline generation (same length as header text)
        result.append('\n')
        for _ in header_chars:
            result.append(underline_char)
        # Move to the newline (or end); normal copying handles it next
        i = j
    return ''.join(result)


if __name__ == "__main__":
    # Test cases students should pass
    test1 = "# Main Title\nContent here\n## Subsection"
    test2 = "Text before\n# Header in middle\nText after"
    test3 = "### This should remain unchanged"
    test4 = "#### Also unchanged\n# But this gets formatted"
    for t in (test1, test2, test3, test4):
        print(repr(parse_markdown_headers(t)))
