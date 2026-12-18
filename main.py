#!/usr/bin/env python3
"""The funniest excuse for missing a meeting, in one sayable sentence.

The line this program writes is:

    My calendar reminded me, I said "five more minutes," and somehow
    my calendar believed me.

Why this construction, and not one of the usual suspects?

1. It is an admission, not an alibi.  The brief asks for an excuse an
   employee could *actually say* to their boss after completely
   forgetting an important meeting.  Traffic, dead alarms, a dog with
   a taste for homework: nobody believes those, and the boss in the
   room knows it.  Confessing the real, small, human failure -- "I
   snoozed the reminder" -- is both more honest and much funnier,
   because every person listening has done exactly the same thing.

2. The calendar is personified, and that is where the joke lives.
   A reminder app is supposed to be the relentless one in the
   relationship.  It nags, it pings, it escalates.  The comedy here
   is a quiet role reversal: the employee negotiates with the
   software as if it were a lenient colleague, and the software --
   absurdly, politely -- takes them at their word.  "Believed me"
   implies the calendar had a choice, weighed the evidence, and
   made the trusting one.  That tiny implied inner life is the
   freshest part of the line.

3. "Somehow" does the heavy lifting in the middle.  It is the word
   people actually use when they are narrating their own
   irresponsibility and would like the causality to stay a little
   blurry.  It also slows the sentence down for half a beat right
   before the punchline, which is exactly where a spoken joke wants
   its pause.

4. The punchline lands on the very last two words.  Everything
   before "believed me" is setup that sounds like a perfectly
   ordinary, slightly sheepish explanation.  Only the final verb
   reframes the whole story, so the laugh arrives at the end of
   the sentence rather than leaking out in the middle -- which is
   how the line would be timed if it were said aloud in a doorway,
   holding a coffee, twenty minutes late.

5. It is short enough to survive being spoken.  Fifteen words, one
   breath, no subordinate clauses to get lost in, no reference that
   needs explaining.  Judged on humor first, then originality, then
   how naturally it sounds spoken aloud, a line that needs a second
   reading has already lost the third criterion.

What this program does, mechanically, is deliberately boring: it
holds the line as a constant, validates it against every constraint
in the competition brief (a single line, at most twenty words,
between one and one hundred and fifty UTF-8 characters, not pure
whitespace, ending in terminal punctuation, and cleanly encodable
as UTF-8), and then writes it, followed by a single newline, to
``entry.txt`` inside the output directory.  The output directory
defaults to ``/output`` and can be overridden with the
``OUTPUT_DIR`` environment variable so the program can be smoke
tested locally without touching the real output path.

Only the Python 3 standard library is used, and only the smallest
corner of it: ``os`` for the environment lookup and the final
permission fix-up, and ``sys`` for a clean non-zero exit if the
line ever fails validation.  Validation failures raise before any
file is touched, so a bad line can never produce a half-written
entry.
"""

import os
import sys

# The entry itself.  Kept as one plain string constant so that what
# is validated below is byte-for-byte what gets written to disk --
# there is no templating, joining, or formatting step in between
# that could quietly change the line after it has been checked.
ENTRY_LINE = (
    'My calendar reminded me, I said "five more minutes," '
    "and somehow my calendar believed me."
)

# The fixed output filename required by the competition brief.
# It is a constant rather than a parameter because the grader looks
# for exactly this name; making it configurable would only create
# a way to get it wrong.
ENTRY_FILENAME = "entry.txt"

# Constraint limits taken directly from the brief: at most twenty
# words, and between one and one hundred and fifty characters.
MAX_WORDS = 20
MIN_CHARS = 1
MAX_CHARS = 150

# Characters that count as terminal punctuation for the final
# character of the line.  A spoken excuse should sound finished,
# so the sentence must close with one of these rather than trailing
# off on a comma or a bare word.
TERMINAL_PUNCTUATION = (".", "!", "?")

# Permission bits for the written file: readable by everyone,
# writable only by the owner.  Set explicitly after writing so the
# result does not depend on whatever umask the grading environment
# happens to run with.
ENTRY_FILE_MODE = 0o644


def count_words(line):
    """Return the number of whitespace-separated words in ``line``.

    Splitting on arbitrary whitespace (rather than a single space)
    matches how a human would count the words when reading the
    sentence aloud, and it also means accidental double spaces can
    never smuggle an extra word past the twenty-word limit.
    """
    return len(line.split())


def validate_line(line):
    """Check ``line`` against every constraint in the brief.

    Returns the line unchanged when it is valid.  Raises
    ``ValueError`` with a specific, human-readable message for the
    first constraint it violates, so a failure during development
    points straight at the problem instead of at a generic error.

    The checks, in order:

    * the value really is a string;
    * it is a single line -- no embedded newline or carriage
      return anywhere, since the entry must be one short line;
    * it is not empty and not pure whitespace;
    * it has no leading or trailing whitespace, so the file content
      is exactly the sentence and nothing else;
    * its character count is within the allowed range;
    * its word count is within the allowed maximum;
    * it ends with terminal punctuation;
    * it round-trips through UTF-8 encoding and decoding without
      loss, proving it can be written as UTF-8 text exactly as
      intended.
    """
    # A non-string here would be a programming error rather than a
    # bad entry, but failing loudly and early is still cheaper
    # than discovering it halfway through the write.
    if not isinstance(line, str):
        raise ValueError(
            "entry line must be a string, got %s" % type(line).__name__
        )

    # Single line means single line: reject both Unix and Windows
    # line endings anywhere inside the text.  The trailing newline
    # in the output file is added at write time and is not part
    # of the line itself.
    if "\n" in line or "\r" in line:
        raise ValueError("entry line must be a single line, no line breaks")

    # An empty or all-whitespace entry would technically be "one
    # line" while saying nothing at all, which the brief forbids.
    if not line.strip():
        raise ValueError("entry line must not be empty or pure whitespace")

    # Leading or trailing spaces would make the written file differ
    # from the sentence a judge reads, so they are not allowed to
    # sneak in through the constant above.
    if line != line.strip():
        raise ValueError("entry line must not have leading/trailing space")

    # Character budget: measured in characters, as the brief states,
    # after the whitespace checks above have pinned down exactly
    # which characters those are.
    char_count = len(line)
    if char_count < MIN_CHARS or char_count > MAX_CHARS:
        raise ValueError(
            "entry line is %d characters; must be between %d and %d"
            % (char_count, MIN_CHARS, MAX_CHARS)
        )

    # Word budget: the headline constraint of the competition.
    word_count = count_words(line)
    if word_count > MAX_WORDS:
        raise ValueError(
            "entry line has %d words; at most %d allowed"
            % (word_count, MAX_WORDS)
        )

    # The sentence must sound finished when spoken, so its final
    # character has to be terminal punctuation.
    if not line.endswith(TERMINAL_PUNCTUATION):
        raise ValueError(
            "entry line must end with terminal punctuation (. ! or ?)"
        )

    # One sentence, not two: terminal punctuation in the body of
    # the line (everything before the final character), followed
    # by a space and a capital letter, means a second sentence has
    # started.  An optional closing quote or bracket between the
    # punctuation and the space still counts, so '." Next' is
    # caught too.  The entry itself is unaffected: its only
    # mid-line punctuation is commas and quotation marks, and its
    # sole full stop is the final character excluded here.
    body = line[:-1]
    for index, char in enumerate(body):
        if char not in TERMINAL_PUNCTUATION:
            continue
        rest = body[index + 1:].lstrip("\"')")
        if len(rest) >= 2 and rest[0] == " " and rest[1].isupper():
            raise ValueError(
                "entry line must be a single sentence; found a "
                "second sentence starting at character %d"
                % (index + 1)
            )

    # UTF-8 round-trip: encode the line and decode it back, then
    # require an exact match.  This proves the bytes written to
    # disk will represent precisely this sentence, with no
    # replacement characters or silent mangling.
    encoded = line.encode("utf-8")
    decoded = encoded.decode("utf-8")
    if decoded != line:
        raise ValueError("entry line does not round-trip through UTF-8")

    # Everything passed; hand the original line back untouched so
    # callers write exactly what was validated.
    return line


def resolve_output_dir():
    """Return the directory the entry file should be written into.

    The ``OUTPUT_DIR`` environment variable wins when it is set to
    a non-empty value, which is what makes local smoke tests
    possible (``OUTPUT_DIR=/tmp/excuse-out python3 main.py``).
    Otherwise the competition default, ``/output``, is used.
    """
    override = os.environ.get("OUTPUT_DIR", "")
    if override.strip():
        return override
    return "/output"


def write_entry(line, output_dir):
    """Write ``line`` plus one newline to ``entry.txt`` in a directory.

    The directory is created if it does not already exist, but it
    is never cleared or emptied: this program owns exactly one
    file in it and has no business touching anything else that
    might be there.  The file itself is written with a plain
    ``open`` to the fixed filename -- no temporary files, no
    renaming dance -- and its permissions are then set to 0644 so
    the grader can read it regardless of the ambient umask.

    Returns the full path of the file that was written.
    """
    # exist_ok=True keeps this idempotent: re-running the program
    # simply rewrites the same entry file with the same content.
    os.makedirs(output_dir, exist_ok=True)

    entry_path = os.path.join(output_dir, ENTRY_FILENAME)

    # Write the validated line followed by exactly one newline, as
    # UTF-8 text.  newline="\n" pins the line ending so the file
    # looks identical on every platform.
    with open(entry_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(line)
        handle.write("\n")

    # Normalise permissions after the write, as promised above.
    os.chmod(entry_path, ENTRY_FILE_MODE)

    return entry_path


def main():
    """Validate the entry line and write it to the output directory.

    Returns 0 on success.  On a validation failure the reason is
    printed to stderr and 1 is returned, and -- because validation
    happens before any filesystem work -- no entry file is created
    or modified in that case.
    """
    try:
        line = validate_line(ENTRY_LINE)
    except ValueError as error:
        print("invalid entry line: %s" % error, file=sys.stderr)
        return 1

    output_dir = resolve_output_dir()
    entry_path = write_entry(line, output_dir)

    # A short confirmation for whoever ran the program by hand,
    # including both counts against their limits, so the headroom
    # under the brief is visible at a glance.  This goes to stdout
    # only; the entry file itself contains nothing but the
    # sentence.
    print(
        "wrote %s (%d/%d words, %d/%d characters)"
        % (entry_path, count_words(line), MAX_WORDS, len(line), MAX_CHARS)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
